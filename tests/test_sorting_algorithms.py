from itertools import zip_longest
from unittest.mock import patch

from sorting_algorithms import (
    bubble_sort, insertion_sort, selection_sort, merge_sort,
    quick_sort, heap_sort, shell_sort, counting_sort, radix_sort,
    bogo_sort, cocktail_shaker_sort, gnome_sort, tim_sort, BogoSortLimitReached
)

ALGORITHMS = [
    bubble_sort, insertion_sort, selection_sort, merge_sort,
    quick_sort, heap_sort, shell_sort, counting_sort, radix_sort,
    bogo_sort, cocktail_shaker_sort, gnome_sort, tim_sort
]

def run_sort(algo, arr, order="Ascending"):
    # Run the generator to completion and return the final array
    data = list(arr)
    gen = algo(data, "color", "highlight", order)
    final_arr = None
    for step in gen:
        final_arr, _, _, _, _ = step
    return final_arr

def test_sorting_ascending(algo):
    if algo.__name__ == "bogo_sort":
        input_arr = [3, 1, 2]
    else:
        input_arr = [64, 34, 25, 12, 22, 11, 90]
    expected = sorted(input_arr)
    result = run_sort(algo, input_arr, "Ascending")
    assert result == expected

def test_sorting_descending(algo):
    if algo.__name__ == "bogo_sort":
        input_arr = [3, 1, 2]
    else:
        input_arr = [64, 34, 25, 12, 22, 11, 90]
    expected = sorted(input_arr, reverse=True)
    result = run_sort(algo, input_arr, "Descending")
    assert result == expected

def test_sorting_empty(algo):
    assert run_sort(algo, [], "Ascending") == []

def test_sorting_single(algo):
    assert run_sort(algo, [42], "Ascending") == [42]


def test_merge_sort_accumulates_metrics():
    for order, expected in (("Ascending", [1, 2, 3, 4]), ("Descending", [4, 3, 2, 1])):
        for data, final_array, totals in (
            ([], [], (0, 0, 0)),
            ([42], [42], (0, 0, 0)),
            ([4, 1, 3, 2], expected, (5, 8, 16)),
        ):
            previous = (0, 0, 0)
            for result, colors, comparisons, swaps, accesses in merge_sort(data, "base", "highlight", order):
                current = (comparisons, swaps, accesses)
                assert all(count >= prior for count, prior in zip(current, previous))
                previous = current
            assert result == final_array
            assert colors == ["base"] * len(data)
            assert previous == totals


def test_quick_sort_accumulates_metrics():
    ascending = quick_sort([4, 1, 3, 2], "base", "highlight", "Ascending")
    descending = quick_sort([4, 1, 3, 2], "base", "highlight", "Descending")
    previous = [(0, 0, 0), (0, 0, 0)]
    final_frames = [None, None]
    for pair in zip_longest(ascending, descending):
        for index, frame in enumerate(pair):
            if frame is None:
                continue
            counts = frame[2:]
            assert all(count >= prior for count, prior in zip(counts, previous[index]))
            previous[index] = counts
            final_frames[index] = frame

    assert final_frames == [
        ([1, 2, 3, 4], ["base"] * 4, 4, 4, 14),
        ([4, 3, 2, 1], ["base"] * 4, 4, 5, 16),
    ]

    for data in ([], [42]):
        assert [frame[2:] for frame in quick_sort(data, "base", "highlight")] == [(0, 0, 0)]


def test_radix_sort_signed_integers():
    for data in ([-8, 3, -15, 0, -8, 112], [-3, -20, -1, -3], [-5, -5]):
        for order in ("Ascending", "Descending"):
            for result, _, comparisons, _, _ in radix_sort(list(data), "base", "highlight", order):
                assert comparisons == 0
            assert result == sorted(data, reverse=order == "Descending")


def test_counting_sort_wide_ranges():
    data = [10**30, -10**30, -5, 0, -5]
    for order in ("Ascending", "Descending"):
        assert run_sort(counting_sort, data, order) == sorted(data, reverse=order == "Descending")
        dense = [-5, 0, -5, 1]
        assert run_sort(counting_sort, dense, order) == sorted(dense, reverse=order == "Descending")


def test_bogo_sort_reports_shuffle_limit():
    generator = bogo_sort([2, 1], "base", "highlight")
    with patch("sorting_algorithms.random.randrange", side_effect=lambda stop: stop - 1):
        for _ in range(500):
            arr, _, _, _, _ = next(generator)
            assert arr == [2, 1]
        try:
            next(generator)
        except BogoSortLimitReached:
            pass
        else:
            raise AssertionError("Bogo Sort should report the unsorted result")

    with patch("sorting_algorithms.random.randrange", return_value=0):
        frames = list(bogo_sort([2, 1], "base", "highlight"))
    assert frames[-1] == ([1, 2], ["base", "base"], 2, 1, 6)
