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

    def test_remove(self):
        q = Queue(1, 3)
        for t in ("a", "b", "c"):
            q.add("r", t)
        self.assertTrue(q.remove("r", "b"))
        self.assertFalse(q.remove("r", "b"))
        self.assertFalse(q.remove("other", "a"))
        self.assertEqual(q.pending("r"), ("a", "c"))
        q.remove("r", "a")
        q.remove("r", "c")
        self.assertTrue(q.add("new", "x"))
        self.assertRaises(ValueError, q.remove, " ", "a")
        self.assertRaises(ValueError, q.remove, "r", None)

    def test_invalid(self):
        for x in (" ", "x"*257, None, 1):
            self.assertRaises(ValueError, Queue().add, x, "track")
            self.assertRaises(ValueError, Queue().add, "room", x)
        for n in (0, True, 1.2, -1):
            self.assertRaises(ValueError, Queue, n)

    def test_concurrent_duplicates(self):
        q = Queue()
        with ThreadPoolExecutor(8) as pool:
            self.assertEqual(sum(pool.map(lambda _: q.add("a", "same"), range(100))), 1)
