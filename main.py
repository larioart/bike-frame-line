# main.py only needs the line, it creates the robots itself
from factory import ProductionLine

line = ProductionLine(10)  # a line with 10 bike frames
line.run()  # run the simulation until all frames are approved or rejected

for entry in line.log:  # print what happened, step by step
    print(entry)
print(f"All frames finished at time {line.time}")

line.print_statistics()  # results of the whole run
