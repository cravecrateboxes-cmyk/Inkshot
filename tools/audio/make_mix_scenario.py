#!/usr/bin/env python3
"""Builds the scenario used to check the Godot mixer against Inkbolt's own audio graph.

  python3 tools/audio/make_mix_scenario.py game/assets/audio/manifest.json <out.json> [--no-compressor]

The scenario is a timed list of IB.Audio.play / gem calls taken from real call sites:
  every one of the 48 sounds alone at gain 1, pitch 1, centred;
  'gun' from 8 directions around the listener at 10 m (listener turned 0.6 rad), and at 0.3 / 5 / 20 / 39 / 41 m;
  the pitches and gains the game uses (0.5 .. 2.0, 0.25 .. 1.4);
  layered moments: a kill, a hurt, shotgun + Legendary ring, an SMG burst, a rocket blast in a fight, a gem chain;
  30 sounds started in the same instant (the 24-voice cap and its stealing rule).
"""
import json, sys, math

args = sys.argv[1:]
nocomp = '--no-compressor' in args
if nocomp: args.remove('--no-compressor')
man = json.load(open(args[0]))['sounds']
ev = []
t = 0.25


def at(dt_after, items):
    global t
    for it in items:
        e = dict(it); e['t'] = round(t, 5); ev.append(e)
    t += dt_after


def slot(name, pitch=1.0):
    return math.ceil((man[name]['duration'] / pitch + 0.3) * 20) / 20


LIS = {'x': 3.0, 'z': -2.0, 'yaw': 0.6}
# 1. every sound alone
for name in man:
    at(slot(name), [{'name': name, 'opts': {}}])
# 2. direction: 8 points on a 10 m circle round the listener
for k in range(8):
    a = k * math.pi / 4
    at(slot('gun'), [{'name': 'gun', 'opts': {'pos': {'x': LIS['x'] + 10 * math.cos(a), 'z': LIS['z'] + 10 * math.sin(a)}}}])
# 3. distance, straight ahead of the listener (forward = (-sin yaw, -cos yaw))
fx, fz = -math.sin(LIS['yaw']), -math.cos(LIS['yaw'])
for d in (0.3, 5, 20, 39, 41):
    at(slot('gun'), [{'name': 'gun', 'opts': {'pos': {'x': LIS['x'] + fx * d + 0.2, 'z': LIS['z'] + fz * d}}}])
# 4. pitch and gain values from the call sites
for name, pitch, gain in (('shove', 0.5, 0.9), ('gun', 0.55, 0.7), ('gun', 0.62, 1.0), ('boom', 1.4, 0.55), ('pip', 1.9, 0.22),
                          ('spinup', 2.0, 0.7), ('crunch', 1.8, 0.7), ('step', 1.0, 1.4), ('shove', 0.65, 1.2), ('sizzle', 1.0, 0.25),
                          ('boom', 1.7, 0.3), ('lock', 1.6, 1.0), ('magIn', 1.3, 0.7), ('hit', 0.6, 0.6)):
    at(slot(name, pitch), [{'name': name, 'opts': {'pitch': pitch, 'gain': gain}}])
# 5. layered moments
at(0.9, [{'name': 'gun', 'opts': {'pitch': 1.05}}, {'name': 'crunch', 'opts': {'pos': {'x': LIS['x'] + 4, 'z': LIS['z'] - 6}}},
         {'name': 'boom', 'opts': {'pos': {'x': LIS['x'] + 4, 'z': LIS['z'] - 6}, 'gain': 0.8 * 0.55, 'pitch': 1.25 - 0.15 * 1.4}}])
at(0.6, [{'name': 'bite', 'opts': {'pos': {'x': LIS['x'] - 1, 'z': LIS['z'] - 1}}}, {'name': 'hurt', 'opts': {'gain': 0.8}},
         {'name': 'shieldBreak', 'opts': {'gain': 0.9}}])
at(0.7, [{'name': 'gun', 'opts': {'pitch': 0.66 * 0.945, 'gain': 1.16}}, {'name': 'pip', 'opts': {'pitch': 1.95, 'gain': 0.22}}])
for k in range(12):   # SMG: 900 rpm
    at(0.0667 if k < 11 else 0.5, [{'name': 'buzz', 'opts': {'pitch': 1.0 + (0.03 if k % 2 else -0.03)}}])
at(1.3, [{'name': 'boom', 'opts': {'pos': {'x': LIS['x'] + 1, 'z': LIS['z'] - 5}, 'gain': 1}}, {'name': 'rocket', 'opts': {'pitch': 1.05}},
         {'name': 'crunch', 'opts': {'pos': {'x': LIS['x'] + 2, 'z': LIS['z'] - 5}}}, {'name': 'crunch', 'opts': {'pos': {'x': LIS['x'] - 2, 'z': LIS['z'] - 6}}},
         {'name': 'hurt', 'opts': {'gain': 0.8}}, {'name': 'boltHit', 'opts': {'pos': {'x': LIS['x'], 'z': LIS['z'] - 1}}}])
for k in range(9):    # gem chain: +1 semitone each, capped at +6
    at(0.12 if k < 8 else 0.4, [{'gem': 100.0 + k * 0.12}])
at(0.4, [{'gem': 200.0}])
# 6. 30 sounds in one instant: 24 voices, the quietest (then oldest) are stolen
burst = []
for k in range(30):
    burst.append({'name': 'servo', 'opts': {'gain': round(0.05 + 0.03 * ((k * 7) % 30), 3), 'pitch': 1.0}})
at(1.0, burst)
sc = {'length': round(t + 0.5, 2), 'listener': LIS, 'events': ev}
if nocomp: sc['compressor'] = False
json.dump(sc, open(args[1], 'w'), indent=0)
print('scenario: %d events, %.1f s -> %s' % (len(ev), sc['length'], args[1]))
