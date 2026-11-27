from factory import Part, Welder, Inspector

# Welder test: 7 cut frames, the welder breaks down after the 5th one
welder = Welder()
for i in range(1, 8):
    frame = Part(i)
    frame.stage = "cut"
    welder.add_to_queue(frame)

for t in range(1, 31):
    done = welder.tick(1)
    print(f"t={t}: {welder}, finished: {done}")
print(f"Welder downtime: {welder.downtime}")

# Inspector test: 7 painted frames, every 6th one is rejected
inspector = Inspector()
for i in range(1, 8):
    frame = Part(i)
    frame.stage = "painted"
    inspector.add_to_queue(frame)

for t in range(1, 15):
    done = inspector.tick(1)
    if done is not None:
        print(f"t={t}: {done}")
