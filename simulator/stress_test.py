"""Offline regression benchmark. Run with py -3 stress_test.py."""
from collections import Counter
from random import Random
from simulator import simulate, STEPS

TARGET = .030


def benchmark(count=1000):
    for case in ('normal', 'noisy', 'large tilt', 'twisted', 'stall', 'loaded stall'):
        rng = Random(2026)
        results = Counter()
        worst = 0
        for seed in range(count):
            a = rng.uniform(.01, .32) if case != 'large tilt' else rng.uniform(.40, .65)
            b = rng.uniform(-a, a)
            heights = [-a, b, a, -b]
            # Rotate the dominant tilt to exercise each corner equally.
            i = seed % 4
            heights = heights[i:] + heights[:i]
            if case == 'twisted':
                heights = [z+d for z,d in zip(heights, [.06,-.06,.06,-.06])]
            stall = None
            if case == 'stall':
                stall = rng.randrange(4)
            if case == 'loaded stall':
                stall = heights.index(-a)
                heights = [z*.30/a for z in heights]
            run = simulate(start=heights, seed=seed, stall=stall,
                           noise=.015 if case == 'noisy' else .003,
                           bow=rng.uniform(-.08,.08),
                           lash=[rng.uniform(0,.032) for _ in heights])
            travel = [0]*4
            for f in run:
                for j,step in enumerate(f['steps']):
                    assert abs(step) <= round(.10*STEPS)
                    travel[j] += step
                    assert abs(travel[j]) <= .5*STEPS
                    heights[j] += f['actual'][j]
            # True fitted plane span for rectangular bilinear supports.
            # A symmetric center bump has zero fitted slope.
            truth = max(abs(heights[2]-heights[0]), abs(heights[3]-heights[1]))
            result = run[-1]['result']
            if result == 'Tilt within tolerance':
                worst = max(worst, truth)
                result = 'within' if truth <= TARGET else 'false acceptance'
            results[result] += 1
        print(case, dict(results), 'max accepted mm', round(worst,6))


if __name__ == '__main__':
    benchmark()
