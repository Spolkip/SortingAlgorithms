"""Non-visual tournament: time every algorithm on the same data."""
import time

from sorting_algorithms import (
    bubble_sort, insertion_sort, selection_sort, merge_sort,
    quick_sort, heap_sort, shell_sort, radix_sort, counting_sort,
)

ALGORITHMS = {
    "Bubble Sort"   : bubble_sort,
    "Insertion Sort": insertion_sort,
    "Selection Sort": selection_sort,
    "Merge Sort"    : merge_sort,
    "Quick Sort"    : quick_sort,
    "Heap Sort"     : heap_sort,
    "Shell Sort"    : shell_sort,
    "Radix Sort"    : radix_sort,
    "Counting Sort" : counting_sort,
}

_BAR = "#0984e3"
_HI  = "#ff7675"


def run_tournament(data, order="Ascending", progress_cb=None):
    """
    Exhaust each algorithm generator on an independent copy of *data*.

    Parameters
    ----------
    data        : list – the source array (not modified)
    order       : 'Ascending' | 'Descending'
    progress_cb : callable(done, total, name) – optional progress hook

    Returns
    -------
    list of dicts, sorted fastest-first:
        rank, algorithm, time_ms, comparisons, swaps, accesses, error
    """
    results = []
    total = len(ALGORITHMS)
    for k, (name, func) in enumerate(ALGORITHMS.items()):
        if progress_cb:
            progress_cb(k, total, name)
        arr = list(data)
        comp = sw = acc = 0
        error = ""
        t0 = time.perf_counter()
        try:
            for step in func(arr, _BAR, _HI, order):
                _, _, comp, sw, acc = step
        except Exception as exc:
            error = str(exc)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        results.append({
            "rank"       : 0,
            "algorithm"  : name,
            "time_ms"    : round(elapsed_ms, 3),
            "comparisons": comp,
            "swaps"      : sw,
            "accesses"   : acc,
            "error"      : error,
        })

    results.sort(key=lambda r: (r["error"] != "", r["time_ms"]))
    for i, r in enumerate(results, 1):
        r["rank"] = i
    return results
