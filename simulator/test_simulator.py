import unittest

from simulator import simulate, STEPS, SCENARIOS


class SimulatorTests(unittest.TestCase):
    def test_convergence(self):
        for name in ("Diagonal tilt", "Raised center", "Uneven backlash"):
            for seed in range(50):
                run = simulate(seed=seed, **SCENARIOS[name])
                self.assertEqual(run[-1]["result"], "Tilt within tolerance")
                for f in run:
                    self.assertEqual(sum(f["steps"]), 0)
                    self.assertLessEqual(max(map(abs, f["steps"])), .10*STEPS+1)

    def test_stops(self):
        for case, reason in [('Stalled front left','prediction'),
                             ('Twisted supports','twist')]:
            self.assertIn(reason, simulate(**SCENARIOS[case])[-1]['result'])
        self.assertIn('iteration', simulate(retries=1)[-1]['result'])
        self.assertIn('travel', simulate(start=(-.7,0,.7,0),retries=10)[-1]['result'])

    def test_bow_preserved(self):
        run = simulate(bow=.1, noise=0, lash=(0,)*4)
        for frame in run:
            self.assertAlmostEqual(frame['residual_span_mm'], .1)

    def test_no_move_when_level(self):
        self.assertEqual(len(simulate(start=(0,)*4)), 1)
