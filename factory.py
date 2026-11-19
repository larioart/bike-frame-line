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
        self.state = "waiting"        # waiting / working
        self.finished_count = 0
        # parts waiting in front of the robot, list that shrinks and expands
        self._queue = []
        self._current_part = None
        self._time_left = 0           # all in starting state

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
        # a free robot takes the first part from the queue
        if self.state == "waiting" and len(self._queue) > 0:
            self._current_part = self._queue.pop(0)
            self._time_left = self.cycle_time
            self.state = "working"

        finished_part = None   # if no frame finishes in this tick, method returns None
        if self.state == "working":
            self._time_left -= dt
            if self._time_left <= 0:  # has the countdown finished?
                self.process(self._current_part)
                finished_part = self._current_part
                self._current_part = None
                self.finished_count += 1
                self.state = "waiting"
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
