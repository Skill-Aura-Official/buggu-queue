import unittest
from concurrent.futures import ThreadPoolExecutor
from buggu import Queue


class TestQueue(unittest.TestCase):
    def test_order(self):
        q = Queue()
        self.assertIsNone(q.take("a"))
        self.assertTrue(q.add("a", "first"))
        q.add("a", "second")
        before = q.pending("a")
        self.assertEqual(q.take("a"), "first")
        self.assertEqual(q.take("a"), "second")
        self.assertEqual(before, ("first", "second"))
        self.assertTrue(q.add("a", "first"))

    def test_isolation(self):
        q = Queue()
        for room in ("a", "b"):
            q.add(room, "song")
        self.assertEqual(q.clear("b"), 1)
        self.assertEqual(q.clear("b"), 0)
        self.assertEqual(q.pending("a"), ("song",))

    def test_capacity(self):
        q = Queue(1, 1)
        q.add("a", "one")
        self.assertFalse(q.add("a", "one"))
        self.assertRaises(OverflowError, q.add, "a", "two")
        self.assertRaises(OverflowError, q.add, "b", "one")
        self.assertEqual(q.take("a"), "one")
        self.assertTrue(q.add("b", "one"))

    def test_invalid(self):
        for x in (" ", "x"*257, None, 1):
            self.assertRaises(ValueError, Queue().add, x, "track")
            self.assertRaises(ValueError, Queue().add, "room", x)
        for n in (0, True, 1.2, -1):
            self.assertRaises(ValueError, Queue, n)

    def test_remove(self):
        q = Queue(rooms=1, tracks=3)
        self.assertFalse(q.remove("a", "missing"))
        q.add("a", "first")
        q.add("a", "second")
        q.add("a", "third")
        self.assertFalse(q.remove("a", "missing"))
        self.assertTrue(q.remove("a", "second"))
        self.assertEqual(q.pending("a"), ("first", "third"))
        self.assertFalse(q.remove("a", "second"))
        self.assertTrue(q.remove("a", "first"))
        self.assertTrue(q.remove("a", "third"))
        # Removing the last track frees the room so another room can be created.
        self.assertTrue(q.add("b", "only"))
        self.assertEqual(q.pending("b"), ("only",))

    def test_concurrent_duplicates(self):
        q = Queue()
        with ThreadPoolExecutor(8) as pool:
            self.assertEqual(sum(pool.map(lambda _: q.add("a", "same"), range(100))), 1)
