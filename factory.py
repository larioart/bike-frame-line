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
                self.process(finished_part)  # last, so the robot can break down in it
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
