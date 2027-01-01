<picture><source media="(max-width: 680px)" srcset="assets/cover-mobile.svg"><img src="assets/cover.svg" alt="Buggu Queue — One queue per room" width="100%"></picture>

# Buggu Queue

A thread-safe music queue that keeps requests in order. Duplicate tracks take one slot per room.

**Python 3.10+** · Standard library only · Runs offline

## Run locally

From the repository root, run the tests and example.

```sh
python -B -m unittest -v
python -B example.py
```

## Example

```python
from buggu import Queue
q = Queue(rooms=10, tracks=2)
assert q.add("lounge", "sunrise")
assert not q.add("lounge", "sunrise")
assert q.add("cafe", "sunrise")
assert q.take("lounge") == "sunrise"
assert q.pending("cafe") == ("sunrise",)
```

Repeated requests return `False`, even if the room is full. New requests over the room or track limit raise `OverflowError`. Taking the last track releases the room. Use `clear(room)` to remove pending items.

## Operational limits

In-memory only. Pass opaque track IDs. Playback, Telegram sessions and persistence stay in the host application.

## First contribution

**Add remove(room, track) to cancel one request.** Keep the order of the remaining tracks. Return False for an absent ID. Removing the last track must free its room.

[Contribution guide](CONTRIBUTING.md) · [Security reports](SECURITY.md)
