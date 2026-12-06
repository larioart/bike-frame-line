from factory import ProductionLine

line = ProductionLine(10)
line.run()

for entry in line.log:
    print(entry)
print(f"All frames finished at time {line.time}")

line.print_statistics()
