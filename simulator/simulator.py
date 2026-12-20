"""Deterministic virtual bed and bounded plane controller. No printer I/O."""
from pathlib import Path
import json
import random
from level import analyze

# FL, FR, RR, RL. Probe rectangle coincides with the support rectangle.
XY = [(0, 0), (170, 0), (170, 170), (0, 170)]
STEPS = 4096 * 3 / .7
SCENARIOS = {
    "Diagonal tilt": {},
    "Raised center": dict(bow=.105),
    "Uneven backlash": dict(lash=(.032, .006, .016, .004)),
    "Stalled front left": dict(stall=0),
    "Twisted supports": dict(start=(.18, -.08, .08, -.18)),
    "Already level": dict(start=(0, 0, 0, 0)),
}


def surface(h, bow=0):
    """Bilinear support response with a fixed parabolic product bump."""
    def height(u, v):
        return ((1-v)*((1-u)*h[0]+u*h[1]) + v*((1-u)*h[3]+u*h[2])
                + 16*bow*u*(1-u)*v*(1-v))
    return [[height(i/4, j/4) for i in range(5)] for j in range(5)]


def plan(metrics):
    # Scale all four together to preserve mean height and avoid adding twist.
    moves = [-(metrics['x_slope']*(x-85) + metrics['y_slope']*(y-85))
             for x, y in XY]
    gain = .68 / max(1, max(map(abs, moves))*.68/.10)
    return [round(z*gain*STEPS) for z in moves]


def simulate(start=(-.32, .08, .32, -.08), bow=.012, noise=.003,
             lash=(.006, .006, .006, .006), stall=None, tolerance=.03,
             retries=5, seed=42):
    rng = random.Random(seed)
    h = list(start)
    travel = [0]*4
    # Position in each gear's free play interval. Begin halfway engaged.
    slack = [b/2 for b in lash]
    history = []
    steps = [0]*4
    actual = [0]*4
    predicted = None
    for k in range(retries+1):
        grid = [[z+rng.uniform(-noise, noise) for z in row] for row in surface(h, bow)]
        m = analyze(dict(mesh_min=[0, 0], mesh_max=[170, 170], probed_matrix=grid))
        error = 0 if predicted is None else max(abs(a-b) for r,s in zip(grid,predicted)
                                               for a,b in zip(r,s))
        frame = dict(grid=grid, steps=steps, actual=actual, error=error, **m)
        history.append(frame)
        reason = None
        if abs(m['diagonal_twist_mm']) > .08:
            reason = 'Stopped · diagonal twist exceeds 0.080 mm'
        elif error > .045:
            reason = 'Stopped · prediction error exceeds 0.045 mm'
        elif m['residual_span_mm'] > .15:
            reason = 'Stopped · surface variation exceeds 0.150 mm'
        elif m['tilt_span_mm'] <= tolerance:
            reason = 'Tilt within tolerance'
        elif k == retries:
            reason = 'Stopped · iteration limit'
        steps = plan(m)
        moves = [s/STEPS for s in steps]
        if not reason and max(abs(t+d) for t,d in zip(travel,moves)) > .5:
            reason = 'Stopped · travel limit'
        if reason:
            frame['result'] = reason
            break
        predicted = [[a+b for a,b in zip(r,s)] for r,s in zip(grid,surface(moves))]
        actual = []
        for i, d in enumerate(moves):
            travel[i] += d
            pos = slack[i]+d
            slack[i] = min(lash[i], max(0, pos))
            delta = 0 if i == stall else pos-slack[i]
            h[i] += delta
            actual.append(delta)
    return history


if __name__ == '__main__':
    root = Path(__file__).parent
    runs = {name: {str(t): simulate(tolerance=t, **params) for t in (.02,.03,.05)}
            for name, params in SCENARIOS.items()}
    page = (root/'viewer.html.in').read_text(encoding='utf8')
    (root/'simulator.html').write_text(page.replace('__RUNS__', json.dumps(runs)),
                                       encoding='utf8')
    for name, variants in runs.items():
        run = variants['0.03']
        print(name, [round(f['tilt_span_mm'],4) for f in run], run[-1]['result'])
