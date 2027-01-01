"""A bounded FIFO per room. Only opaque track identifiers are needed."""
from collections import deque
from threading import Lock


def _check(key):
    if not isinstance(key, str) or not key.strip() or len(key) > 256:
        raise ValueError("expected an identifier of 1 to 256 characters")


class Queue:
    def __init__(self, rooms=100, tracks=50):
        if any(type(n) is not int or n < 1 for n in (rooms, tracks)):
            raise ValueError("capacities must be positive integers")
        self._rooms, self._tracks = rooms, tracks
        self._data = {}
        self._lock = Lock()

    def add(self, room, track):
        """Return False for a duplicate. Reject new work at capacity."""
        _check(room)
        _check(track)
        with self._lock:
            if room not in self._data and len(self._data) >= self._rooms:
                raise OverflowError("room limit reached")
            queue = self._data.setdefault(room, deque())
            if track in queue:
                return False
            if len(queue) >= self._tracks:
                raise OverflowError("track limit reached")
            queue.append(track)
            return True

    def take(self, room):
        """Return the oldest pending item or None. Release empty rooms."""
        _check(room)
        with self._lock:
            queue = self._data.get(room)
            if not queue:
                return None
            item = queue.popleft()
            if not queue:
                del self._data[room]
            return item

    def pending(self, room):
        _check(room)
        with self._lock:
            return tuple(self._data.get(room, ()))

    def clear(self, room):
        _check(room)
        with self._lock:
            return len(self._data.pop(room, ()))

    def remove(self, room, track):
        """Cancel one request. Return False if it is absent. Release empty rooms."""
        _check(room)
        _check(track)
        with self._lock:
            queue = self._data.get(room)
            if not queue or track not in queue:
                return False
            queue.remove(track)
            if not queue:
                del self._data[room]
            return True
