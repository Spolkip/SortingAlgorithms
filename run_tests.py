import sys
from tests.test_record_sorting import *
from tests.test_sorting_algorithms import *

if __name__ == "__main__":
    test_sorting_recorder_init()
    test_sorting_recorder_update_stats()
    test_sorting_recorder_start_recording()
    test_merge_sort_accumulates_metrics()
    test_quick_sort_accumulates_metrics()
    
    for algo in ALGORITHMS:
        print(f"Testing {algo.__name__}...")
        test_sorting_ascending(algo)
        test_sorting_descending(algo)
        test_sorting_empty(algo)
        test_sorting_single(algo)
    
    print("All tests passed.")
