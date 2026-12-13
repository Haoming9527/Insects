"""Regression check on the exported, quantized transforms used by both players.

Run with Python (no display or Blender process required). Distances refer to
the middle of the hooks and the tapered analytic twig, in millimetres.
"""
from projector import Model, assets
import numpy as np

FLIGHTS = [
    ('K', 38.6, 57., (102, 6, 102), (-212, 292, 124)),
    ('D', 60.45, 77.54, (-112, 154, 83), (-112, 154, 83)),
    ('K', 89.2, 110., (-212, 292, 124), (-212, 292, 124)),
]

def verify(model):
    names = {name: ids[0] for _, ids, _, _, name in model.meta['table']}
    subjects = dict(zip('BKD', model.meta['targets'], strict=True))
    worst_slide, closest, smallest = 0., np.inf, np.inf
    for label, start, end, launch, perch in FLIGHTS:
        root = subjects[label]
        for landing, time, base in [(False, start, launch), (True, end, perch)]:
            # Exercise both the actual frame samples and browser interpolation.
            offsets = np.arange(-72, 73) * .5
            frames = np.round(time * 24) + offsets
            transforms = np.array([model.pose(f) for f in frames])
            chest = transforms[:, root]
            planted = (offsets >= 0) if landing else ((offsets >= -9) & (offsets <= 0))
            events = []
            for i, x in enumerate((1.56, .42, -1.59)):
                pair = []
                for side, sign in (('R', -1), ('L', 1)):
                    name = f'{label} {side}{i+1} • tarsus'
                    idx = names[name]
                    parent = idx
                    for _ in range(3):
                        parent = int(model.rest[parent, 0])
                    assert parent == root, name
                    ankle = transforms[:, idx]
                    foot = ankle[:, :, :3] @ [x, -sign * 1.91, -1.06] + ankle[:, :, 3]
                    local = np.einsum('nji,nj->ni', chest[:, :, :3], foot - chest[:, :, 3])
                    # A leg welded to the thorax would be motionless in this space.
                    travel = np.linalg.norm(np.ptp(local, axis=0))
                    assert travel > 3., (name, time, travel)
                    smallest = min(smallest, travel)
                    slide = np.linalg.norm(np.ptp(foot[planted], axis=0))
                    assert slide < .025, (name, time, slide)
                    worst_slide = max(worst_slide, slide)
                    xx, yy, zz = (foot - base).T
                    radius = np.interp(xx, [-21, 4, 17], [3.97, 3.77, 3.55])
                    centre = -13.23 + np.minimum(0., (xx - 4) * .016)
                    clearance = np.hypot(yy, zz - centre) - radius
                    assert clearance.min() >= 0., (name, time, clearance.min())
                    assert clearance[planted].max() < .10, (name, time)
                    closest = min(closest, clearance.min())
                    touching = offsets[clearance < .10]
                    pair.append(touching.min() if landing else touching.max())
                events.append(np.mean(pair))
            order = np.argsort(events).tolist()
            expected = [2, 1, 0] if landing and label == 'D' else [0, 1, 2]
            assert order == expected, (label, time, events)
            print(label, time, 'contact order', [n + 1 for n in order])
    print('Maximum planted drift %.4f mm. Minimum tip clearance %.4f mm.' %
          (worst_slide, closest))
    print('Smallest diagonal of a foot trajectory relative to its thorax %.2f mm.' % smallest)

if __name__ == '__main__':
    verify(Model(assets / 'island.bin'))
