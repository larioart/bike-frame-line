from factory import Part, Cutter

cutter = Cutter()
for i in range(1, 4):
    cutter.add_to_queue(Part(i))

for t in range(1, 8):
    done = cutter.tick(1)
    print(f"t={t}: {cutter}, finished: {done}")
