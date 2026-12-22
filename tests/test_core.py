import unittest

from actions.decision import DecisionFilter
from features.normalise import normalise
from models.knn import predict


class CoreTests(unittest.TestCase):
    def test_normalise_ignores_position_and_size(self):
        hand = [(i, i * 2) for i in range(21)]
        moved = [(x * 3 + 50, y * 3 + 20) for x, y in hand]
        for a, b in zip(normalise(hand), normalise(moved)):
            self.assertAlmostEqual(a, b)

    def test_far_pose_is_none(self):
        self.assertEqual(predict([("fist", [0, 0])], [9, 9])[0], "none")

    def test_filter_fires_once(self):
        f = DecisionFilter()
        fired = [f.update("fist", t / 10) for t in range(30)]
        self.assertEqual(fired.count("fist"), 1)


if __name__ == "__main__":
    unittest.main()
