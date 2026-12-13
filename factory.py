# ABC and abstractmethod make an abstract base class
from abc import ABC, abstractmethod


class Part:        # one bike frame moving along the production line.

    def __init__(self, part_id):  # runs when a new frame is created, e.g. Part(1)
        self.part_id = part_id  # number of the frame, used in the log
        self.stage = "raw"  # every new frame starts as raw

    def __repr__(self):
        # returns a string representing the part with its ID and current stage
        return f"Frame {self.part_id} ({self.stage})"


class Robot(ABC):     # base class for all stations, each stage adds its own process()

    def __init__(self, name, cycle_time, accepts):  # called from the children with super()
        self.name = name              # name of the station, shown in the log
        self.cycle_time = cycle_time  # time steps needed for one part
        self.accepts = accepts        # stage of the parts this robot can take
        self.state = "waiting"        # waiting / working / broken
        self.finished_count = 0       # how many frames this robot has finished
        # parts waiting in front of the robot, list that shrinks and expands
        self._queue = []
        self._current_part = None     # the frame being worked on now, None = no frame
        self._time_left = 0           # all in starting state
        self.downtime = 0             # time steps spent broken
        self._repair_left = 0         # time steps until the repair is done
        self.max_queue = 0            # longest queue seen in front of the robot

    def add_to_queue(self, part):
        if part.stage != self.accepts:  # checks whether part is in correct stage
            raise ValueError(  # stops the program with an error message
                f"{self.name} cannot process stage '{part.stage}'")
        self._queue.append(part)  # adds the frame to the end of the queue

    def queue_length(self):
        return len(self._queue)  # returns the number of parts in the queue

    def tick(self, dt):
        # Move the robot forward by dt time steps.
        # Returns the part if it was finished in this step, otherwise None.

        # a broken robot does nothing, it only waits for the repair
        if self.state == "broken":
            self._repair_left -= dt   # the repair gets closer to the end
            self.downtime += dt       # count this step as lost time
            if self._repair_left <= 0:  # repair finished?
                self.state = "waiting"  # the robot can work again
            return None  # a broken robot never finishes a frame

        # a free robot takes the first part from the queue
        if self.state == "waiting" and len(self._queue) > 0:
            # take the first frame (first in, first out)
            self._current_part = self._queue.pop(0)
            self._time_left = self.cycle_time        # start the countdown for this frame
            self.state = "working"

        finished_part = None   # if no frame finishes in this tick, method returns None
        if self.state == "working":
            self._time_left -= dt  # one more step of work done
            if self._time_left <= 0:  # has the countdown finished?
                finished_part = self._current_part  # remember the frame to return it
                self._current_part = None           # the robot is empty again
                self.finished_count += 1
                self.state = "waiting"              # ready for the next frame
                # last, so the robot can break down in it
                # each child class does its own work here
                self.process(finished_part)
        return finished_part  # the finished frame, or None

    @abstractmethod  # every child class must write its own process()
    def process(self, part):
        # What the robot does with the part. Every child class defines it.
        pass  # "do nothing" just to fill the syntax gap

    def __repr__(self):  # text shown when the robot is printed
        return f"{self.name} ({self.state}, queue: {len(self._queue)})"


class Cutter(Robot):
    # Cuts the raw tubes.

    def __init__(self):
        # name, 2 steps per frame, takes raw frames
        super().__init__("Cutter", 2, "raw")

    def process(self, part):
        part.stage = "cut"  # the frame moves to the next stage


class Welder(Robot):
    # Welds the cut tubes together. After every 5th frame it breaks down.

    def __init__(self):
        # name, 3 steps per frame, takes cut frames
        super().__init__("Welder", 3, "cut")
        self._repair_time = 3  # how long one repair takes

    def process(self, part):
        part.stage = "welded"
        if self.finished_count % 5 == 0:  # every 5th frame
            self.state = "broken"  # the next ticks go to the repair
            self._repair_left = self._repair_time  # start the repair countdown


class Painter(Robot):
    # Paints the welded frames. It is the slowest station.

    def __init__(self):
        # 4 steps per frame, the longest cycle
        super().__init__("Painter", 4, "welded")

    def process(self, part):
        part.stage = "painted"


class Inspector(Robot):
    # Checks the painted frames. Every 6th frame is rejected as defective.

    def __init__(self):
        # 2 steps per frame, takes painted frames
        super().__init__("Inspector", 2, "painted")

    def process(self, part):
        if self.finished_count % 6 == 0:  # every 6th frame
            part.stage = "rejected"  # defective, the frame leaves the line
        else:
            part.stage = "approved"  # good frame, finished product


class ProductionLine:
    # The whole line: holds the robots and the frames and moves frames between stations.

    def __init__(self, frame_count):  # frame_count = how many frames to produce
        # the robots in the order of the production process
        self.robots = [Cutter(), Welder(), Painter(), Inspector()]
        self.parts = []  # all frames, needed later for counting and is_finished
        self.time = 0    # the clock, counts the time steps
        self.log = []  # one text line for every finished step

        # all raw frames wait in front of the first robot
        for i in range(1, frame_count + 1):  # IDs 1 to frame_count, range stops before the end
            part = Part(i)  # new raw frame
            self.parts.append(part)
            self.robots[0].add_to_queue(part)  # robots[0] is the Cutter

    def step(self):
        # One time step of the whole line, every robot gets one tick.
        self.time += 1  # move the clock first, so the log starts at t=1
        for i in range(len(self.robots)):  # i = 0, 1, 2, 3, we need i to find the next robot
            robot = self.robots[i]
            state_before = robot.state  # remember the state before the tick
            done = robot.tick(1)  # finished frame or None
            if done is not None:  # a frame was finished in this step
                self.log.append(f"t={self.time}: {robot.name} finished {done}")
                # pass the frame to the next robot, the last robot has none
                if i + 1 < len(self.robots):
                    self.robots[i + 1].add_to_queue(done)

            # compare the state before and after the tick, so breakdowns show in the log
            if state_before != "broken" and robot.state == "broken":
                self.log.append(f"t={self.time}: {robot.name} broke down")
            elif state_before == "broken" and robot.state != "broken":
                self.log.append(f"t={self.time}: {robot.name} repaired")

        # remember the longest queue in front of each robot
        for robot in self.robots:
            if robot.queue_length() > robot.max_queue:  # longer than the record?
                robot.max_queue = robot.queue_length()  # new record

    def is_finished(self):
        # the line is done when every frame is either approved or rejected
        for part in self.parts:
            if part.stage != "approved" and part.stage != "rejected":  # still on the line
                return False  # one unfinished frame is enough
        return True  # outside the loop, reached only if all frames are done

    def run(self):
        # keep stepping until all frames are finished
        while not self.is_finished():
            self.step()

    def count_stage(self, stage):
        # how many frames are in the given stage
        count = 0
        for part in self.parts:
            if part.stage == stage:
                count += 1  # one more frame in this stage
        return count  # after the loop, when all frames are checked

    def print_statistics(self):
        if self.time == 0:  # nothing ran, and we must not divide by zero
            print("No simulation was run.")
            return  # leave the method early

        approved = self.count_stage("approved")
        rejected = self.count_stage("rejected")
        success_rate = approved / \
            len(self.parts) * 100  # share of good frames in %

        print("--- Statistics ---")
        print(f"Total time: {self.time}")
        print(f"Frames produced: {approved}, rejected: {rejected}")
        # .1f = one decimal place
        print(f"Inspection success rate: {success_rate:.1f} %")

        # the bottleneck is the robot that spent the most time working
        # start with the first robot as the best so far
        bottleneck = self.robots[0]
        for robot in self.robots:
            busy_time = robot.finished_count * robot.cycle_time  # steps spent working
            usage = busy_time / self.time * 100  # busy time as % of the whole run
            print(f"{robot.name}: finished {robot.finished_count}, "
                  f"downtime {robot.downtime}, longest queue {robot.max_queue}, "
                  f"busy {usage:.0f} %")
            if busy_time > bottleneck.finished_count * bottleneck.cycle_time:  # worked more?
                bottleneck = robot  # new bottleneck
        print(f"Bottleneck: {bottleneck.name}")
