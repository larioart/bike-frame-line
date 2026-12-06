from abc import ABC, abstractmethod


class Part:        # one bike frame moving along the production line.

    def __init__(self, part_id):
        self.part_id = part_id
        self.stage = "raw"  # every new frame starts as as raw

    def __repr__(self):
        # returns a string representing the part with its ID and current stage
        return f"Frame {self.part_id} ({self.stage})"


class Robot(ABC):     # base class for all stations, each stage adds its own process()

    def __init__(self, name, cycle_time, accepts):
        self.name = name
        self.cycle_time = cycle_time  # time steps needed for one part
        self.accepts = accepts        # stage of the parts this robot can take
        self.state = "waiting"        # waiting / working / broken
        self.finished_count = 0
        # parts waiting in front of the robot, list that shrinks and expands
        self._queue = []
        self._current_part = None
        self._time_left = 0           # all in starting state
        self.downtime = 0             # time steps spent broken
        self._repair_left = 0         # time steps until the repair is done
        self.max_queue = 0            # longest queue seen in front of the robot

    def add_to_queue(self, part):
        if part.stage != self.accepts:  # checks whether part is in correct stage
            raise ValueError(
                f"{self.name} cannot process stage '{part.stage}'")
        self._queue.append(part)  # adds the frame to the end of the queue

    def queue_length(self):
        return len(self._queue)  # returns the number of parts in the queue

    def tick(self, dt):
        # Move the robot forward by dt time steps.
        # Returns the part if it was finished in this step, otherwise None.

        # a broken robot does nothing, it only waits for the repair
        if self.state == "broken":
            self._repair_left -= dt
            self.downtime += dt
            if self._repair_left <= 0:
                self.state = "waiting"
            return None

        # a free robot takes the first part from the queue
        if self.state == "waiting" and len(self._queue) > 0:
            self._current_part = self._queue.pop(0)
            self._time_left = self.cycle_time
            self.state = "working"

        finished_part = None   # if no frame finishes in this tick, method returns None
        if self.state == "working":
            self._time_left -= dt
            if self._time_left <= 0:  # has the countdown finished?
                finished_part = self._current_part
                self._current_part = None
                self.finished_count += 1
                self.state = "waiting"
                # last, so the robot can break down in it
                self.process(finished_part)
        return finished_part

    @abstractmethod
    def process(self, part):
        # What the robot does with the part. Every child class defines it.
        pass  # "do nothing" just to fill the syntax gap

    def __repr__(self):
        return f"{self.name} ({self.state}, queue: {len(self._queue)})"


class Cutter(Robot):
    # Cuts the raw tubes.

    def __init__(self):
        super().__init__("Cutter", 2, "raw")

    def process(self, part):
        part.stage = "cut"


class Welder(Robot):
    # Welds the cut tubes together. After every 5th frame it breaks down.

    def __init__(self):
        super().__init__("Welder", 3, "cut")
        self._repair_time = 3  # how long one repair takes

    def process(self, part):
        part.stage = "welded"
        if self.finished_count % 5 == 0:  # every 5th frame
            self.state = "broken"
            self._repair_left = self._repair_time


class Painter(Robot):
    # Paints the welded frames. It is the slowest station.

    def __init__(self):
        super().__init__("Painter", 4, "welded")

    def process(self, part):
        part.stage = "painted"


class Inspector(Robot):
    # Checks the painted frames. Every 6th frame is rejected as defective.

    def __init__(self):
        super().__init__("Inspector", 2, "painted")

    def process(self, part):
        if self.finished_count % 6 == 0:  # every 6th frame
            part.stage = "rejected"
        else:
            part.stage = "approved"


class ProductionLine:
    # The whole line: holds the robots and the frames and moves frames between stations.

    def __init__(self, frame_count):
        # the robots in the order of the production process
        self.robots = [Cutter(), Welder(), Painter(), Inspector()]
        self.parts = []
        self.time = 0
        self.log = []  # one text line for every finished step

        # all raw frames wait in front of the first robot
        for i in range(1, frame_count + 1):
            part = Part(i)
            self.parts.append(part)
            self.robots[0].add_to_queue(part)

    def step(self):
        # One time step of the whole line, every robot gets one tick.
        self.time += 1
        for i in range(len(self.robots)):
            robot = self.robots[i]
            done = robot.tick(1)
            if done is not None:
                self.log.append(f"t={self.time}: {robot.name} finished {done}")
                # pass the frame to the next robot, the last robot has none
                if i + 1 < len(self.robots):
                    self.robots[i + 1].add_to_queue(done)

        # remember the longest queue in front of each robot
        for robot in self.robots:
            if robot.queue_length() > robot.max_queue:
                robot.max_queue = robot.queue_length()

    def is_finished(self):
        # the line is done when every frame is either approved or rejected
        for part in self.parts:
            if part.stage != "approved" and part.stage != "rejected":
                return False
        return True

    def run(self):
        # keep stepping until all frames are finished
        while not self.is_finished():
            self.step()

    def count_stage(self, stage):
        # how many frames are in the given stage
        count = 0
        for part in self.parts:
            if part.stage == stage:
                count += 1
        return count

    def print_statistics(self):
        if self.time == 0:  # nothing ran, and we must not divide by zero
            print("No simulation was run.")
            return

        approved = self.count_stage("approved")
        rejected = self.count_stage("rejected")
        success_rate = approved / len(self.parts) * 100

        print("--- Statistics ---")
        print(f"Total time: {self.time}")
        print(f"Approved: {approved}, rejected: {rejected}")
        print(f"Inspection success rate: {success_rate:.1f} %")

        # the bottleneck is the robot that spent the most time working
        bottleneck = self.robots[0]
        for robot in self.robots:
            busy_time = robot.finished_count * robot.cycle_time
            usage = busy_time / self.time * 100
            print(f"{robot.name}: finished {robot.finished_count}, "
                  f"downtime {robot.downtime}, longest queue {robot.max_queue}, "
                  f"busy {usage:.0f} %")
            if busy_time > bottleneck.finished_count * bottleneck.cycle_time:
                bottleneck = robot
        print(f"Bottleneck: {bottleneck.name}")
