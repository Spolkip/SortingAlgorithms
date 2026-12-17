from sorting_algorithms import (
    bubble_sort, insertion_sort, selection_sort, merge_sort,
    quick_sort, heap_sort, shell_sort, counting_sort, radix_sort,
    bogo_sort, cocktail_shaker_sort, gnome_sort, tim_sort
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
