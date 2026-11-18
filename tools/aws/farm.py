#!/usr/bin/env python3
"""Render farm on the AWS boxes (tools/aws/gpu.py owns the boxes; credentials from INKSHOT_AWS_CSV, default
/root/.inkshot/aws.csv, kept OUTSIDE the repo; never printed).

The repo (/home/user/Inkshot) and the Inkbolt checkout (/home/user/inkbolt_) are mirrored on every box at the SAME
absolute paths, so commands and their arguments run unchanged there. Only changed files travel (S3, size + mtime).

  farm.py exec [--gpu|--cpu|--any] [--inkbolt] [--put PATH]... [--get DIR]... [--timeout S] -- <shell command>
      (--inkbolt also mirrors /home/user/inkbolt_; automatic for 'node ...' and tools/ref/ commands)
      sync the working tree, upload each --put file / folder (e.g. a reference JSON in a scratch folder), run the
      command in /home/user/Inkshot on the least busy box, then download each --get folder back to the same path.
      The command's output tail is printed; exit code = the command's.
  farm.py shot [...same options] -- <tools/gd.sh shot arguments>      = exec ... -- tools/gd.sh shot <args>
  farm.py setup                    install Godot 4.4.1, xvfb, lavapipe, fonts, Node + Playwright Chromium on running boxes
  farm.py status | start | stop

Box: Godot renders with lavapipe (as here) unless FARM_GPU_GODOT=1 on a GPU box. Chromium (tools/ref/*.js) uses the
GPU on the GPU box when IB_GPU=1 is set (exec --gpu sets it).
"""
import json, os, sys, time, uuid, tarfile, tempfile, subprocess, fcntl
os.environ.setdefault('INKSHOT_AWS_CSV', '/root/.inkshot/aws.csv')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gpu  # noqa: E402

REPO = '/home/user/Inkshot'
INKBOLT = '/home/user/inkbolt_'
STATE_DIR = '/root/.inkshot'
EXCL_DIRS = {'.git', '.godot', 'builds', 'export', 'node_modules', '__pycache__', 'dist'}
GODOT_URL = 'https://github.com/godotengine/godot/releases/download/4.4.1-stable/Godot_v4.4.1-stable_linux.x86_64.zip'


def _bucket():
    return gpu.st()['bucket']


def _walk(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in EXCL_DIRS]
        for f in files:
            p = os.path.join(d, f)
            try:
                s = os.stat(p)
            except FileNotFoundError:
                continue
            yield p, s.st_size, int(s.st_mtime)


def sync(root):
    """upload changed files of root to s3://bucket/tree<root>; returns the number uploaded"""
    os.makedirs(STATE_DIR, exist_ok=True)
    mf = os.path.join(STATE_DIR, 'sync-%s.json' % root.strip('/').replace('/', '_'))
    lock = open(mf + '.lock', 'w'); fcntl.flock(lock, fcntl.LOCK_EX)
    try:
        old = json.load(open(mf)) if os.path.exists(mf) else {}
        new, up = {}, []
        for p, sz, mt in _walk(root):
            new[p] = [sz, mt]
            if old.get(p) != [sz, mt]:
                up.append(p)
        gone = [p for p in old if p not in new]
        b = _bucket()
        from concurrent.futures import ThreadPoolExecutor
        def put(p):
            gpu.s3.upload_file(p, b, 'tree' + p)
        with ThreadPoolExecutor(16) as ex:
            list(ex.map(put, up))
        if gone:
            gpu.s3.put_object(Bucket=b, Key='tree-gone/%s-%s.txt' % (int(time.time()), uuid.uuid4().hex[:6]), Body='\n'.join(gone).encode())
        json.dump(new, open(mf, 'w'))
        return len(up)
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)


BOX_PRE = r'''
set +e
export GODOT=/opt/godot/godot HOME=/root
B=$IB_BUCKET
mkdir -p /home/user /work/out
exec 9>/work/sync.lock; flock 9
aws s3 sync --quiet s3://$B/tree/home/user/Inkshot /home/user/Inkshot
[ -n "$FARM_INKBOLT" ] && aws s3 sync --quiet s3://$B/tree/home/user/inkbolt_ /home/user/inkbolt_
for g in $(aws s3 ls s3://$B/tree-gone/ | awk '{print $4}'); do
  if [ ! -f /work/gone-done/$g ]; then aws s3 cp --quiet s3://$B/tree-gone/$g - | while read -r f; do rm -f "$f"; done; mkdir -p /work/gone-done; touch /work/gone-done/$g; fi
done
chmod +x /home/user/Inkshot/tools/*.sh 2>/dev/null
ln -sfn /home/user/Inkshot /home/user/inkshot
[ -d /opt/pw/node_modules ] && ln -sfn /opt/pw/node_modules /home/user/Inkshot/tools/ref/node_modules
# re-import only what changed (Godot keeps its own cache in game/.godot on the box)
cd /home/user/Inkshot && timeout 1800 tools/gd.sh import > /work/import.log 2>&1
flock -u 9
'''


def _box_script(cmd, puts, gets, jid, kind):
    lines = [BOX_PRE]
    for p in puts:
        lines.append('mkdir -p %s && aws s3 cp --quiet s3://$B/jobs/%s/put.tgz - | tar -xzf - -C /' % ('/work', jid))
        break
    env = 'export GODOT=/opt/godot/godot DISPLAY= HOME=/root;'
    if kind == 'gpu':
        env += ' export IB_GPU=1;'
    lines.append('cd /home/user/Inkshot; %s ( %s ) > /work/out/%s.log 2>&1; rc=$?' % (env, cmd, jid))
    lines.append('echo "farm rc $rc"; tail -c 6000 /work/out/%s.log' % jid)
    tgt = ' '.join("'%s'" % g.lstrip('/') for g in gets)
    lines.append('cd / && tar -czf /work/out/%s.tgz %s work/out/%s.log 2>/dev/null; aws s3 cp --quiet /work/out/%s.tgz s3://$B/jobs/%s/out.tgz; rm -f /work/out/%s.tgz' % (jid, tgt, jid, jid, jid, jid))
    lines.append('exit $rc')
    return '\n'.join(lines)


def exec_(argv, shot=False):
    kind, puts, gets, timeout, i, inkbolt = 'cpu', [], [], 3600, 0, False
    while i < len(argv) and argv[i] != '--':
        a = argv[i]
        if a == '--gpu': kind = 'gpu'
        elif a == '--cpu': kind = 'cpu'
        elif a == '--any': kind = 'any'
        elif a == '--inkbolt': inkbolt = True
        elif a == '--put': puts.append(os.path.abspath(argv[i + 1])); i += 1
        elif a == '--get': gets.append(os.path.abspath(argv[i + 1])); i += 1
        elif a == '--timeout': timeout = int(argv[i + 1]); i += 1
        i += 1
    rest = argv[i + 1:]
    cmd = ('tools/gd.sh shot ' if shot else '') + ' '.join(_q(x) for x in rest) if rest else ''
    if not cmd:
        raise SystemExit('nothing to run')
    if kind == 'any':
        kind = 'gpu' if _running('gpu') else 'cpu'
    if kind == 'gpu' and not _running('gpu'):
        print('farm: GPU box not running, using a CPU box'); kind = 'cpu'
    n = sync(REPO)
    inkb = inkbolt or (rest and rest[0] == 'node') or any('tools/ref/' in x for x in rest)
    if inkb:
        n += sync(INKBOLT)
    jid = time.strftime('%m%d%H%M%S') + uuid.uuid4().hex[:4]
    b = _bucket()
    if puts:
        f = os.path.join(tempfile.gettempdir(), 'farmput-%s.tgz' % jid)
        with tarfile.open(f, 'w:gz') as t:
            for p in puts:
                t.add(p, arcname=p.lstrip('/'))
        gpu.s3.upload_file(f, b, 'jobs/%s/put.tgz' % jid); os.remove(f)
    for g in gets:
        os.makedirs(g, exist_ok=True)
    sh = _box_script(cmd, puts, gets, jid, kind)
    if inkb:
        sh = 'export FARM_INKBOLT=1\n' + sh
    f = os.path.join(tempfile.gettempdir(), 'farm-%s.sh' % jid); open(f, 'w').write(sh)
    print('farm: %d file(s) synced, job %s on %s box' % (n, jid, kind)); sys.stdout.flush()
    rc = _run(f, timeout, kind); os.remove(f)
    o = os.path.join(tempfile.gettempdir(), 'farmout-%s.tgz' % jid)
    try:
        gpu.s3.download_file(b, 'jobs/%s/out.tgz' % jid, o)
        with tarfile.open(o) as t:
            t.extractall('/', filter='fully_trusted')
        os.remove(o)
        log = '/work/out/%s.log' % jid
        if os.path.exists(log):
            print('farm: full log', log)
    except Exception as e:
        print('farm: no outputs:', e)
    for k in ('put.tgz', 'out.tgz'):
        try: gpu.s3.delete_object(Bucket=b, Key='jobs/%s/%s' % (jid, k))
        except Exception: pass
    return rc


def _q(x):
    return x if all(c.isalnum() or c in '-_=./:,@%+' for c in x) else "'" + x.replace("'", "'\\''") + "'"


def _running(kind):
    L = gpu.ids() if kind == 'gpu' else gpu.cpu_ids()
    if not L: return False
    for r in gpu.ec2.describe_instances(InstanceIds=L)['Reservations']:
        for x in r['Instances']:
            if x['State']['Name'] == 'running': return True
    return False


def _run(path, timeout, kind):
    """gpu.run without its prints of the full output; returns the command's exit code"""
    d = gpu.st(); inst = gpu.pick(kind)
    script = open(path).read()
    pre = 'touch /var/run/inkbolt-active; export HOME=/root; export PATH=/usr/local/bin:$PATH; export IB_BUCKET=%s\n' % d['bucket']
    c = gpu.ssm.send_command(InstanceIds=[inst], DocumentName='AWS-RunShellScript', TimeoutSeconds=int(timeout) + 60,
                             Parameters={'commands': [pre + script], 'executionTimeout': [str(int(timeout))]})
    cid = c['Command']['CommandId']; t0 = time.time(); o = {}
    while True:
        time.sleep(4)
        try:
            o = gpu.ssm.get_command_invocation(CommandId=cid, InstanceId=inst)
        except gpu.ssm.exceptions.InvocationDoesNotExist:
            continue
        if o['Status'] not in ('Pending', 'InProgress', 'Delayed'):
            break
        if time.time() - t0 > timeout + 180:
            break
    print('farm: box %s status %s rc %s %ds' % (inst, o.get('Status'), o.get('ResponseCode'), time.time() - t0))
    print(o.get('StandardOutputContent', '')[-6000:])
    err = o.get('StandardErrorContent', '')
    if err.strip():
        print('--stderr--'); print(err[-1500:])
    rc = o.get('ResponseCode', 1)
    return rc if isinstance(rc, int) and rc >= 0 else 1


SETUP = r'''
set -x
export DEBIAN_FRONTEND=noninteractive
command -v aws || (snap install aws-cli --classic && ln -sf /snap/bin/aws /usr/local/bin/aws)
apt-get update -y -q
apt-get install -y -q xvfb mesa-vulkan-drivers libvulkan1 vulkan-tools unzip fontconfig fonts-dejavu-core libxcursor1 libxinerama1 libxrandr2 libxi6 libgl1 libasound2t64 || apt-get install -y -q xvfb mesa-vulkan-drivers libvulkan1 unzip
mkdir -p /opt/godot && cd /opt/godot
[ -x /opt/godot/godot ] || (curl -fsSL -o g.zip GODOTURL && unzip -oq g.zip && mv Godot_v4.4.1-stable_linux.x86_64 godot && rm g.zip)
/opt/godot/godot --version
command -v node || (curl -fsSL https://nodejs.org/dist/v22.23.0/node-v22.23.0-linux-x64.tar.xz | tar -xJ -C /opt && ln -sf /opt/node-v22.23.0-linux-x64/bin/* /usr/local/bin/)
[ -d /opt/pw/node_modules/playwright ] || (mkdir -p /opt/pw && cd /opt/pw && npm init -y >/dev/null && npm i playwright@1.63.0 && npx playwright install --with-deps chromium)
nproc; free -g | head -2; df -h / | tail -1
nvidia-smi -L 2>/dev/null || echo no-gpu
touch /var/run/inkbolt-active /var/run/inkbolt-ready
echo SETUP-OK
'''.replace('GODOTURL', GODOT_URL)


def setup():
    L = gpu.ids() + gpu.cpu_ids(); run = []
    for r in gpu.ec2.describe_instances(InstanceIds=L)['Reservations']:
        for x in r['Instances']:
            if x['State']['Name'] == 'running': run.append(x['InstanceId'])
    cids = {}
    for i in run:
        c = gpu.ssm.send_command(InstanceIds=[i], DocumentName='AWS-RunShellScript', TimeoutSeconds=1800,
                                 Parameters={'commands': [SETUP], 'executionTimeout': ['1700']})
        cids[i] = c['Command']['CommandId']
    for i, cid in cids.items():
        while True:
            time.sleep(8)
            try:
                o = gpu.ssm.get_command_invocation(CommandId=cid, InstanceId=i)
            except gpu.ssm.exceptions.InvocationDoesNotExist:
                continue
            if o['Status'] not in ('Pending', 'InProgress', 'Delayed'):
                break
        out = o.get('StandardOutputContent', '')
        print(i, o['Status'], 'SETUP-OK' in out); print(out[-700:])


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    if a[0] == 'exec': sys.exit(exec_(a[1:]))
    if a[0] == 'shot': sys.exit(exec_(a[1:], shot=True))
    if a[0] == 'setup': setup()
    elif a[0] == 'status': gpu.status()
    elif a[0] == 'stop': gpu.stop()
    elif a[0] == 'start':
        for L in (gpu.cpu_ids(), gpu.ids()):
            try: gpu.ec2.start_instances(InstanceIds=L); print('starting', len(L))
            except Exception as e: print('start failed:', str(e)[:160])
    else: print(__doc__)
