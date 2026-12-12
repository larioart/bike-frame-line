from factory import Part, Cutter, Welder, ProductionLine


def test_new_part_is_raw():
    # every new frame must start in the "raw" stage
    part = Part(1)
    assert part.stage == "raw"


def test_wrong_stage_is_refused():
    # the Welder only accepts cut frames, so a raw frame must raise an error
    welder = Welder()
    part = Part(1)
    try:
        welder.add_to_queue(part)
        assert False  # we should never get here
    except ValueError:
        pass  # the error came, so the test passed
    assert welder.queue_length() == 0


def test_cutter_cuts_part():
    # the Cutter needs 2 time steps, then the frame is cut
    cutter = Cutter()
    part = Part(1)
    cutter.add_to_queue(part)
    assert cutter.tick(1) is None  # after 1 step it is not finished yet
    assert cutter.tick(1) == part  # after 2 steps it is returned
    assert part.stage == "cut"


def test_welder_breaks_down():
    # after the 5th frame the Welder must break down
    welder = Welder()
    for i in range(1, 6):
        part = Part(i)
        part.stage = "cut"  # the Welder only takes cut frames
        welder.add_to_queue(part)
    for i in range(15):  # 5 frames x 3 time steps
        welder.tick(1)
    assert welder.finished_count == 5
    assert welder.state == "broken"


def test_whole_line():
    # 10 frames: every 6th is rejected, so 9 approved and 1 rejected
    line = ProductionLine(10)
    line.run()
    assert line.is_finished()
    assert line.count_stage("approved") == 9
    assert line.count_stage("rejected") == 1
    assert line.time == 44


test_new_part_is_raw()
test_wrong_stage_is_refused()
test_cutter_cuts_part()
test_welder_breaks_down()
test_whole_line()
print("All tests passed")
