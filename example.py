from buggu import Queue
q = Queue(rooms=10, tracks=2)
assert q.add("lounge", "sunrise")
assert not q.add("lounge", "sunrise")
assert q.add("cafe", "sunrise")
assert q.take("lounge") == "sunrise"
assert q.pending("cafe") == ("sunrise",)
