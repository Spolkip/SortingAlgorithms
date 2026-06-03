from record_sorting import SortingRecorder

def test_sorting_recorder_init():
    recorder = SortingRecorder()
    assert recorder.comparisons == 0
    assert recorder.swaps == 0
    assert recorder.accesses == 0
    assert recorder.start_time == 0

def test_sorting_recorder_update_stats():
    recorder = SortingRecorder()
    recorder.update_stats(10, 5, 20)
    assert recorder.comparisons == 10
    assert recorder.swaps == 5
    assert recorder.accesses == 20

def test_sorting_recorder_start_recording():
    recorder = SortingRecorder()
    recorder.update_stats(10, 5, 20)
    recorder.start_recording()
    assert recorder.comparisons == 0
    assert recorder.swaps == 0
    assert recorder.accesses == 0
    assert recorder.start_time > 0
