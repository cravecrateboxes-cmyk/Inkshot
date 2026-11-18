#!/usr/bin/env python3
"""Inkbolt GPU box control (credentials come from the environment or INKSHOT_AWS_CSV; never printed, never committed).
  gpu.py setup        bucket + role + instance profile (idempotent)
  gpu.py launch [n]   start the g5.2xlarge box(es); with n, make sure n boxes exist (jobs go to the least busy one)
  gpu.py status
  gpu.py run <file.sh> [timeout_s]   run a shell script as root on the box via SSM; prints the output tail
  gpu.py put <local> <key> / get <key> <local>    S3 transfer
  gpu.py stop / terminate / cleanup (terminate + delete bucket, role, profile)
"""
import csv, json, os, sys, time, uuid
import boto3, botocore

CSV = os.environ.get('INKSHOT_AWS_CSV', '/root/.inkshot/aws.csv')   # access-key CSV kept OUTSIDE the repo (default path)
REG = 'us-east-1'
NAME = 'inkbolt-gpu'
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gpu_state.json')
if CSV and os.path.exists(CSV):
    _k = list(csv.reader(open(CSV)))[1]
    S = boto3.session.Session(aws_access_key_id=_k[0], aws_secret_access_key=_k[1], region_name=REG)
    del _k
else:                                          # default: AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY from the environment
    S = boto3.session.Session(region_name=REG)
ec2, iam, s3, ssm = S.client('ec2'), S.client('iam'), S.client('s3'), S.client('ssm')


def st():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def save(d):
    json.dump(d, open(STATE, 'w'), indent=1)


USERDATA = r'''#!/bin/bash
set -x
exec > /var/log/inkbolt-setup.log 2>&1
# idle watchdog: power off (instance stops) after 20 min with no job activity
cat > /usr/local/bin/inkbolt-idle.sh <<'EOF'
#!/bin/bash
M=/var/run/inkbolt-active
[ -f $M ] || touch $M
while true; do
  sleep 60
  if pgrep -f "ssm-document-worker|ssm-session-worker|_script.sh" >/dev/null; then touch $M; continue; fi
  if [ $(( $(date +%s) - $(stat -c %Y $M) )) -gt 1200 ]; then shutdown -h now; fi
done
EOF
chmod +x /usr/local/bin/inkbolt-idle.sh
cat > /etc/systemd/system/inkbolt-idle.service <<'EOF'
[Unit]
Description=inkbolt idle stop
[Service]
ExecStartPre=/bin/touch /var/run/inkbolt-active
ExecStart=/usr/local/bin/inkbolt-idle.sh
Restart=always
[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload; systemctl enable --now inkbolt-idle.service
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y unzip xz-utils libxi6 libxkbcommon0 libxrender1 libxxf86vm1 libxfixes3 libgl1 libegl1 libsm6 libice6 awscli || true
command -v aws || snap install aws-cli --classic || true
ln -sf /snap/bin/aws /usr/local/bin/aws 2>/dev/null || true
curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR=/usr/local/bin sh
uv python install 3.13
uv venv -p 3.13 /opt/ibpy
/opt/ibpy/bin/python -m ensurepip || true
uv pip install -p /opt/ibpy/bin/python bpy==5.3.0 numpy pillow
curl -fsSL https://nodejs.org/dist/v22.23.0/node-v22.23.0-linux-x64.tar.xz | tar -xJ -C /opt && ln -sf /opt/node-v22.23.0-linux-x64/bin/* /usr/local/bin/
mkdir -p /opt/pw && cd /opt/pw && npm init -y >/dev/null && npm i playwright@1.63.0 && npx playwright install --with-deps chromium
touch /var/run/inkbolt-ready
'''


def setup():
    d = st()
    if 'bucket' not in d:
        d['bucket'] = 'inkbolt-gpu-' + uuid.uuid4().hex[:10]
        s3.create_bucket(Bucket=d['bucket'])
        s3.put_public_access_block(Bucket=d['bucket'], PublicAccessBlockConfiguration={
            'BlockPublicAcls': True, 'IgnorePublicAcls': True, 'BlockPublicPolicy': True, 'RestrictPublicBuckets': True})
        save(d)
    try:
        iam.create_role(RoleName=NAME, AssumeRolePolicyDocument=json.dumps({'Version': '2012-10-17', 'Statement': [
            {'Effect': 'Allow', 'Principal': {'Service': 'ec2.amazonaws.com'}, 'Action': 'sts:AssumeRole'}]}),
            Description='Inkbolt GPU build box')
    except iam.exceptions.EntityAlreadyExistsException:
        pass
    iam.attach_role_policy(RoleName=NAME, PolicyArn='arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore')
    iam.put_role_policy(RoleName=NAME, PolicyName='inkbolt-bucket', PolicyDocument=json.dumps({'Version': '2012-10-17', 'Statement': [
        {'Effect': 'Allow', 'Action': ['s3:GetObject', 's3:PutObject', 's3:DeleteObject', 's3:ListBucket'],
         'Resource': ['arn:aws:s3:::%s' % d['bucket'], 'arn:aws:s3:::%s/*' % d['bucket']]}]}))
    try:
        iam.create_instance_profile(InstanceProfileName=NAME)
        iam.add_role_to_instance_profile(InstanceProfileName=NAME, RoleName=NAME)
    except iam.exceptions.EntityAlreadyExistsException:
        pass
    d['setup'] = True; save(d)
    print('setup ok, bucket', d['bucket'])


def ids():
    d = st(); l = d.get('instances') or ([d['instance']] if d.get('instance') else [])
    return l


def _ready(i):
    """True when the box is running, SSM online and its setup finished"""
    d = st(); rd = d.setdefault('ready', [])
    if i in rd: return True
    try:
        c = ssm.send_command(InstanceIds=[i], DocumentName='AWS-RunShellScript', TimeoutSeconds=60,
                             Parameters={'commands': ['test -f /var/run/inkbolt-ready && echo READY || echo NO']})
        cid = c['Command']['CommandId']
        for _ in range(12):
            time.sleep(5)
            try:
                o = ssm.get_command_invocation(CommandId=cid, InstanceId=i)
            except ssm.exceptions.InvocationDoesNotExist:
                continue
            if o['Status'] not in ('Pending', 'InProgress', 'Delayed'):
                ok = 'READY' in o.get('StandardOutputContent', '')
                if ok:
                    d = st(); d.setdefault('ready', []).append(i); save(d)
                return ok
    except Exception:
        return False
    return False


def pick(kind='gpu'):
    """the least busy ready box of that kind; starts stopped boxes when none is running"""
    for attempt in range(90):
        L = ids() if kind == 'gpu' else cpu_ids(); states = {}
        for r in ec2.describe_instances(InstanceIds=L)['Reservations']:
            for x in r['Instances']: states[x['InstanceId']] = x['State']['Name']
        online = set()
        info = ssm.describe_instance_information(Filters=[{'Key': 'InstanceIds', 'Values': L}])['InstanceInformationList']
        for x in info:
            if x['PingStatus'] == 'Online': online.add(x['InstanceId'])
        cand = [i for i in L if states.get(i) == 'running' and i in online and _ready(i)]
        if cand:
            def load(i):
                n = 0
                for stt in ('InProgress',):
                    n += len(ssm.list_commands(InstanceId=i, Filters=[{'key': 'Status', 'value': stt}]).get('Commands', []))
                return n
            return min(cand, key=lambda i: (load(i), L.index(i)))
        stopped = [i for i in L if states.get(i) == 'stopped']
        if stopped:
            ec2.start_instances(InstanceIds=stopped); print('starting', len(stopped), 'box(es)')
        time.sleep(20)
    raise SystemExit('no GPU box became ready')


def launch(n=None):
    """launch [n]: make sure n boxes exist and run (default: start the existing ones, or launch one)"""
    d = st(); L = ids()
    if n is not None:
        n = int(n)
        live = []
        if L:
            for r in ec2.describe_instances(InstanceIds=L)['Reservations']:
                for x in r['Instances']:
                    if x['State']['Name'] != 'terminated': live.append(x['InstanceId'])
        stopped = []
        if live:
            for r in ec2.describe_instances(InstanceIds=live)['Reservations']:
                for x in r['Instances']:
                    if x['State']['Name'] == 'stopped': stopped.append(x['InstanceId'])
        if stopped:
            ec2.start_instances(InstanceIds=stopped); print('starting', stopped)
        while len(live) < n:
            live.append(_new()); print('launched', live[-1])
        d = st(); d['instances'] = live; d['instance'] = live[0]
        d['ready'] = [i for i in d.get('ready', []) if i in live]; save(d)
        return
    if d.get('instance'):
        r = ec2.describe_instances(InstanceIds=[d['instance']])['Reservations'][0]['Instances'][0]
        s_ = r['State']['Name']
        if s_ in ('running', 'pending'):
            print('already', s_); return
        if s_ == 'stopped':
            ec2.start_instances(InstanceIds=[d['instance']]); print('starting'); return
        if s_ != 'terminated':
            print('state', s_); return
    i = _new(); d = st(); d['instance'] = i; d['instances'] = [i]; save(d)
    print('launched', i)


def cpu_ids():
    return st().get('cpu', [])


def launch_cpu(n=2):
    """launch_cpu [n]: make sure n CPU-only helper boxes (m6i.2xlarge) exist and run"""
    n = int(n); live = []
    if cpu_ids():
        for r in ec2.describe_instances(InstanceIds=cpu_ids())['Reservations']:
            for x in r['Instances']:
                if x['State']['Name'] != 'terminated': live.append((x['InstanceId'], x['State']['Name']))
    stopped = [i for i, s_ in live if s_ == 'stopped']
    if stopped:
        ec2.start_instances(InstanceIds=stopped); print('starting', stopped)
    live = [i for i, _ in live]
    while len(live) < n:
        live.append(_new('cpu')); print('launched cpu', live[-1])
    d = st(); d['cpu'] = live; save(d)


def _new(kind='gpu'):
    if kind == 'cpu':
        ami = ssm.get_parameter(Name='/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id')['Parameter']['Value']
        itype, vol, tag = 'm6i.2xlarge', 100, NAME + '-cpu'
    else:
        ami = ssm.get_parameter(Name='/aws/service/deeplearning/ami/x86_64/base-oss-nvidia-driver-gpu-ubuntu-24.04/latest/ami-id')['Parameter']['Value']
        itype, vol, tag = 'g5.2xlarge', 150, NAME
    for attempt in range(6):
        try:
            r = ec2.run_instances(ImageId=ami, InstanceType=itype, MinCount=1, MaxCount=1,
                                  IamInstanceProfile={'Name': NAME}, UserData=USERDATA,
                                  InstanceInitiatedShutdownBehavior='stop',
                                  BlockDeviceMappings=[{'DeviceName': '/dev/sda1', 'Ebs': {'VolumeSize': vol, 'VolumeType': 'gp3', 'DeleteOnTermination': True}}],
                                  MetadataOptions={'HttpTokens': 'required'},
                                  TagSpecifications=[{'ResourceType': 'instance', 'Tags': [{'Key': 'Name', 'Value': tag}, {'Key': 'project', 'Value': 'inkbolt'}]}])
            break
        except botocore.exceptions.ClientError as e:
            c = e.response['Error']['Code']
            if c in ('InvalidParameterValue',) and 'iamInstanceProfile' in str(e) and attempt < 5:
                time.sleep(10); continue
            raise
    return r['Instances'][0]['InstanceId']


def status():
    L = ids() + cpu_ids()
    if not L:
        print('no instance'); return
    for i in L:
        r = ec2.describe_instances(InstanceIds=[i])['Reservations'][0]['Instances'][0]
        info = ssm.describe_instance_information(Filters=[{'Key': 'InstanceIds', 'Values': [i]}])['InstanceInformationList']
        busy = sum(len(ssm.list_commands(InstanceId=i, Filters=[{'key': 'Status', 'value': k}]).get('Commands', [])) for k in ('InProgress',))
        print(i, r['InstanceType'], r['State']['Name'], 'ssm:', info[0]['PingStatus'] if info else 'not registered', 'ready:', i in st().get('ready', []), 'jobs:', busy)


def run(path, timeout=3000, kind='gpu'):
    d = st(); inst = pick(kind); print('box', kind, inst)
    script = open(path).read()
    pre = 'touch /var/run/inkbolt-active; export HOME=/root; export PATH=/opt/ibpy/bin:/usr/local/bin:$PATH; export IB_BUCKET=%s\n' % d['bucket']
    c = ssm.send_command(InstanceIds=[inst], DocumentName='AWS-RunShellScript', TimeoutSeconds=int(timeout) + 60,
                         Parameters={'commands': [pre + script], 'executionTimeout': [str(int(timeout))]})
    cid = c['Command']['CommandId']
    t0 = time.time()
    while True:
        time.sleep(10)
        try:
            o = ssm.get_command_invocation(CommandId=cid, InstanceId=inst)
        except ssm.exceptions.InvocationDoesNotExist:
            continue
        if o['Status'] not in ('Pending', 'InProgress', 'Delayed'):
            break
        if time.time() - t0 > int(timeout) + 120:
            break
    print('status', o['Status'], 'rc', o.get('ResponseCode'), '%ds' % (time.time() - t0))
    print(o.get('StandardOutputContent', '')[-3000:])
    err = o.get('StandardErrorContent', '')
    if err:
        print('--stderr--'); print(err[-1500:])


def cpujob(root, cmd, *outs, timeout=5400):
    """like job, on a CPU-only helper box (software WebGL; Blender on CPU): walk tests, collision audits, zcheck"""
    job(root, cmd, *outs, timeout=timeout, kind='cpu')


def job(root, cmd, *outs, timeout=5400, kind='gpu'):
    """ship <root> (a repo checkout or worktree: Play Inkbolt.html + Source without dist/node_modules) to the box, run
    <cmd> in <root> there (Chromium on the GPU, bpy with OptiX), bring back <outs> (paths relative to root) into root"""
    import subprocess, tempfile
    root = os.path.abspath(root); jid = time.strftime('%m%d%H%M%S') + uuid.uuid4().hex[:4]
    tgz = os.path.join(tempfile.gettempdir(), 'ibjob-%s.tgz' % jid)
    subprocess.check_call(['tar', '-czf', tgz, '-C', root, '--exclude=Source/node_modules', '--exclude=Source/dist',
                           '--exclude=.git', '--exclude=.claude', '--exclude=*.blend1', 'Play Inkbolt.html', 'Source'])
    put(tgz, 'jobs/%s/src.tgz' % jid); os.remove(tgz)
    q = lambda x: "'" + x.replace("'", "'\\''") + "'"
    sh = """set -e
W=/work/{j}; mkdir -p $W; cd $W
find /work -mindepth 1 -maxdepth 1 -mmin +240 -exec rm -rf {{}} + || true
aws s3 cp --quiet s3://$IB_BUCKET/jobs/{j}/src.tgz . && tar -xzf src.tgz && rm src.tgz
ln -sfn /opt/pw/node_modules Source/node_modules
{gpused}grep -rl -- "--use-angle=swiftshader" Source/tests Source/tools 2>/dev/null | xargs -r sed -i "s/'--use-angle=swiftshader', '--enable-unsafe-swiftshader'/'--use-angle=gl-egl'/; s/'--use-angle=swiftshader'/'--use-angle=gl-egl'/"
{env}
set +e
( {cmd} ) > job.log 2>&1; rc=$?
echo "job rc $rc"; tail -40 job.log
tar -czf out.tgz job.log {outs} 2>/dev/null; aws s3 cp --quiet out.tgz s3://$IB_BUCKET/jobs/{j}/out.tgz
exit $rc
""".format(gpused='' if kind == 'gpu' else 'true || ', env='export IB_GPU=1 LOAD_MS=${LOAD_MS:-120000}' if kind == 'gpu' else 'export LOAD_MS=${LOAD_MS:-300000}', j=jid, cmd=cmd, outs=' '.join(q(o) for o in outs))
    f = os.path.join(tempfile.gettempdir(), 'ibjob-%s.sh' % jid); open(f, 'w').write(sh)
    run(f, timeout, kind); os.remove(f)
    o = os.path.join(tempfile.gettempdir(), 'ibout-%s.tgz' % jid)
    try:
        get('jobs/%s/out.tgz' % jid, o)
        subprocess.check_call(['tar', '-xzf', o, '-C', root]); os.remove(o)
        os.replace(os.path.join(root, 'job.log'), os.path.join(root, 'Source', 'dist', 'gpu-job-%s.log' % jid)) if os.path.isdir(os.path.join(root, 'Source', 'dist')) else None
    except Exception as e:
        print('no outputs:', e)
    for k in ('src.tgz', 'out.tgz'):
        try: s3.delete_object(Bucket=st()['bucket'], Key='jobs/%s/%s' % (jid, k))
        except Exception: pass


def put(local, key):
    s3.upload_file(local, st()['bucket'], key); print('put', key)


def get(key, local):
    s3.download_file(st()['bucket'], key, local); print('got', local)


def stop():
    ec2.stop_instances(InstanceIds=ids() + cpu_ids()); print('stopping', len(ids() + cpu_ids()))


def terminate():
    ec2.terminate_instances(InstanceIds=ids() + cpu_ids()); print('terminating', len(ids() + cpu_ids()))


def cleanup():
    d = st()
    if ids() + cpu_ids():
        ec2.terminate_instances(InstanceIds=ids() + cpu_ids())
        ec2.get_waiter('instance_terminated').wait(InstanceIds=ids() + cpu_ids())
    try:
        iam.remove_role_from_instance_profile(InstanceProfileName=NAME, RoleName=NAME); iam.delete_instance_profile(InstanceProfileName=NAME)
    except Exception:
        pass
    try:
        iam.detach_role_policy(RoleName=NAME, PolicyArn='arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore')
        iam.delete_role_policy(RoleName=NAME, PolicyName='inkbolt-bucket'); iam.delete_role(RoleName=NAME)
    except Exception:
        pass
    if d.get('bucket'):
        b = S.resource('s3').Bucket(d['bucket']); b.objects.all().delete(); b.delete()
    print('cleaned up')


if __name__ == '__main__':
    a = sys.argv[1:]
    {'setup': setup, 'status': status, 'stop': stop, 'terminate': terminate, 'cleanup': cleanup}.get(a[0], lambda: None)() \
        if a[0] not in ('run', 'put', 'get', 'job', 'cpujob', 'launch', 'launch_cpu') else {'run': run, 'put': put, 'get': get, 'job': job, 'cpujob': cpujob, 'launch': launch, 'launch_cpu': launch_cpu}[a[0]](*a[1:])
