import unittest
from tracker import Tracker


class TrackerTests(unittest.TestCase):
    def test_identity_and_count_state_persist(self):
        tracker = Tracker()
        first = tracker.update([(10, 10, 20, 20)])[0]
        first.counted = True
        second = tracker.update([(15, 10, 20, 20)])[0]
        self.assertEqual(first.id, second.id)
        self.assertTrue(second.counted)

    def test_expiration(self):
        tracker = Tracker(max_missed=1)
        tracker.update([(0, 0, 10, 10)])
        tracker.update([])
        tracker.update([])
        self.assertEqual(tracker.tracks, {})

    def test_distant_detection_gets_new_id(self):
        tracker = Tracker(max_distance=10)
        first = tracker.update([(0, 0, 10, 10)])[0]
        second = tracker.update([(100, 0, 10, 10)])[0]
        self.assertNotEqual(first.id, second.id)
