import random

def bubble_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    comparisons = swaps = accesses = 0
    n = len(arr)
    for i in range(n):
        for j in range(n - i - 1):
            comparisons += 1
            accesses += 2
            yield arr, [bar_highlight if x == j or x == j+1 else bar_color for x in range(n)], comparisons, swaps, accesses
            if (order == "Ascending" and arr[j] > arr[j + 1]) or (order == "Descending" and arr[j] < arr[j + 1]):
                if log_callback:
                    log_callback(f"Swapping {arr[j]} (index {j}) with {arr[j+1]} (index {j+1})")
                swaps += 1
                accesses += 2
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                yield arr, [bar_highlight if x == j or x == j+1 else bar_color for x in range(n)], comparisons, swaps, accesses
    yield arr, [bar_color for _ in range(n)], comparisons, swaps, accesses

def insertion_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    comparisons = swaps = accesses = 0
    n = len(arr)
    for i in range(1, n):
        key = arr[i]
        accesses += 1
        j = i - 1
        while j >= 0:
            comparisons += 1
            accesses += 1
            if (order == "Ascending" and arr[j] > key) or (order == "Descending" and arr[j] < key):
                if log_callback:
                    log_callback(f"Moving {arr[j]} (index {j}) to index {j+1}")
                swaps += 1
                accesses += 1
                arr[j + 1] = arr[j]
                j -= 1
                yield arr, [bar_highlight if x == j+1 or x == i else bar_color for x in range(n)], comparisons, swaps, accesses
            else:
                break
        if j + 1 != i:
            if log_callback:
                log_callback(f"Placing {key} at index {j+1}")
            accesses += 1
            arr[j + 1] = key
            yield arr, [bar_highlight if x == j+1 else bar_color for x in range(n)], comparisons, swaps, accesses
    yield arr, [bar_color for _ in range(n)], comparisons, swaps, accesses

def selection_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    comparisons = swaps = accesses = 0
    n = len(arr)
    for i in range(n):
        extreme_idx = i
        for j in range(i + 1, n):
            comparisons += 1
            accesses += 2
            yield arr, [bar_highlight if x == j or x == extreme_idx else bar_color for x in range(n)], comparisons, swaps, accesses
            if (order == "Ascending" and arr[j] < arr[extreme_idx]) or (order == "Descending" and arr[j] > arr[extreme_idx]):
                extreme_idx = j
        if i != extreme_idx:
            if log_callback:
                log_callback(f"Swapping {arr[i]} (index {i}) with {arr[extreme_idx]} (index {extreme_idx})")
            swaps += 1
            accesses += 2
            arr[i], arr[extreme_idx] = arr[extreme_idx], arr[i]
            yield arr, [bar_highlight if x == i or x == extreme_idx else bar_color for x in range(n)], comparisons, swaps, accesses
    yield arr, [bar_color for _ in range(n)], comparisons, swaps, accesses

def merge_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    comparisons = swaps = accesses = 0

    def merge(first, middle, last):
        nonlocal comparisons, swaps, accesses
        left = arr[first:middle + 1]
        right = arr[middle + 1:last + 1]
        # Count reads from the main array when copying into the merge buffers.
        accesses += len(left) + len(right)
        i = j = 0
        for k in range(first, last + 1):
            if i < len(left) and j < len(right):
                comparisons += 1
                take_left = (
                    (order == "Ascending" and left[i] <= right[j])
                    or (order == "Descending" and left[i] >= right[j])
                )
            else:
                take_left = i < len(left)

            if take_left:
                arr[k] = left[i]
                i += 1
            else:
                arr[k] = right[j]
                j += 1

            # The Swaps counter tracks placements for merge sort.
            swaps += 1
            accesses += 1
            if log_callback:
                log_callback(f"Placing {arr[k]} at index {k}")
            yield arr, [bar_highlight if x == k else bar_color for x in range(len(arr))], comparisons, swaps, accesses

    def sort_range(first, last):
        if first < last:
            middle = (first + last) // 2
            yield from sort_range(first, middle)
            yield from sort_range(middle + 1, last)
            yield from merge(first, middle, last)
        yield arr, [bar_color for _ in range(len(arr))], comparisons, swaps, accesses

    yield from sort_range(0, len(arr) - 1)

# ── Quick Sort ────────────────────────────────────────────────────────────────
# _partition is now a plain function (not a generator) that returns a tuple.
# _quick_sort yields its own visualisation frames around the partition call.

def quick_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    yield from _quick_sort(arr, 0, len(arr)-1, bar_color, bar_highlight, order, log_callback)

def _quick_sort(arr, low, high, bar_color, bar_highlight, order, log_callback=None):
    comparisons = swaps = accesses = 0
    if low < high:
        # Yield each swap frame produced during partitioning
        for frame in _partition_gen(arr, low, high, bar_color, bar_highlight, order, log_callback):
            yield frame

        # After partitioning, read the final pivot position
        pi = _partition_result[0]
        comparisons += _partition_result[1]
        swaps      += _partition_result[2]
        accesses   += _partition_result[3]

        yield arr, [bar_highlight if x == pi else bar_color for x in range(len(arr))], comparisons, swaps, accesses
        yield from _quick_sort(arr, low, pi - 1, bar_color, bar_highlight, order, log_callback)
        yield from _quick_sort(arr, pi + 1, high, bar_color, bar_highlight, order, log_callback)
    yield arr, [bar_color for _ in range(len(arr))], comparisons, swaps, accesses

# Module-level mutable store so _partition_gen can communicate its return value
_partition_result = [0, 0, 0, 0]  # [pivot_index, comparisons, swaps, accesses]

def _partition_gen(arr, low, high, bar_color, bar_highlight, order, log_callback=None):
    """Generator that yields swap frames and stores its result in _partition_result."""
    comparisons = swaps = accesses = 0
    pivot = arr[high]
    accesses += 1
    i = low - 1
    for j in range(low, high):
        comparisons += 1
        accesses += 1
        if (order == "Ascending" and arr[j] < pivot) or (order == "Descending" and arr[j] > pivot):
            i += 1
            if log_callback:
                log_callback(f"Swapping {arr[i]} (index {i}) with {arr[j]} (index {j})")
            swaps += 1
            accesses += 2
            arr[i], arr[j] = arr[j], arr[i]
            yield arr, [bar_highlight if x == i or x == j else bar_color for x in range(len(arr))], comparisons, swaps, accesses
    # Place pivot
    if log_callback:
        log_callback(f"Placing pivot {pivot} at index {i+1}")
    swaps += 1
    accesses += 2
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    _partition_result[0] = i + 1
    _partition_result[1] = comparisons
    _partition_result[2] = swaps
    _partition_result[3] = accesses

def heap_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    comparisons = swaps = accesses = 0
    n = len(arr)

    def heapify(n, i):
        nonlocal comparisons, swaps, accesses
        extreme = i
        l = 2 * i + 1
        r = 2 * i + 2

        if l < n:
            comparisons += 1
            accesses += 2
            if (order == "Ascending" and arr[l] > arr[extreme]) or (order == "Descending" and arr[l] < arr[extreme]):
                extreme = l
        if r < n:
            comparisons += 1
            accesses += 2
            if (order == "Ascending" and arr[r] > arr[extreme]) or (order == "Descending" and arr[r] < arr[extreme]):
                extreme = r

        if extreme != i:
            if log_callback:
                log_callback(f"Swapping {arr[i]} (index {i}) with {arr[extreme]} (index {extreme})")
            swaps += 1
            accesses += 2
            arr[i], arr[extreme] = arr[extreme], arr[i]
            yield arr, [bar_highlight if x == i or x == extreme else bar_color for x in range(len(arr))], comparisons, swaps, accesses
            yield from heapify(n, extreme)

    for i in range(n // 2 - 1, -1, -1):
        yield from heapify(n, i)

    for i in range(n - 1, 0, -1):
        if log_callback:
            log_callback(f"Swapping root {arr[0]} (index 0) with {arr[i]} (index {i})")
        swaps += 1
        accesses += 2
        arr[i], arr[0] = arr[0], arr[i]
        yield arr, [bar_highlight if x == i or x == 0 else bar_color for x in range(len(arr))], comparisons, swaps, accesses
        yield from heapify(i, 0)

    yield arr, [bar_color for _ in range(len(arr))], comparisons, swaps, accesses

def shell_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    comparisons = swaps = accesses = 0
    n = len(arr)
    gap = n // 2

    while gap > 0:
        for i in range(gap, n):
            temp = arr[i]
            accesses += 1
            j = i
            while j >= gap:
                comparisons += 1
                accesses += 1
                if (order == "Ascending" and arr[j - gap] > temp) or (order == "Descending" and arr[j - gap] < temp):
                    if log_callback:
                        log_callback(f"Moving {arr[j - gap]} (index {j-gap}) to index {j}")
                    swaps += 1
                    accesses += 1
                    arr[j] = arr[j - gap]
                    yield arr, [bar_highlight if x == j or x == j-gap else bar_color for x in range(len(arr))], comparisons, swaps, accesses
                    j -= gap
                else:
                    break
            if j != i:
                if log_callback:
                    log_callback(f"Placing {temp} at index {j}")
                accesses += 1
                arr[j] = temp
                yield arr, [bar_highlight if x == j else bar_color for x in range(len(arr))], comparisons, swaps, accesses
        gap //= 2

    yield arr, [bar_color for _ in range(len(arr))], comparisons, swaps, accesses

def counting_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    """Fixed: highlight uses loop index, not element value."""
    comparisons = swaps = accesses = 0
    if not arr:
        yield arr, [], comparisons, swaps, accesses
        return

    max_val = max(arr)
    min_val = min(arr)
    range_val = max_val - min_val + 1
    count = [0] * range_val
    output = [0] * len(arr)

    # Count occurrences – highlight the position being counted
    for idx, num in enumerate(arr):
        count[num - min_val] += 1
        accesses += 1
        yield arr, [bar_highlight if x == idx else bar_color for x in range(len(arr))], comparisons, swaps, accesses

    # Cumulative sum
    if order == "Descending":
        for i in range(len(count) - 2, -1, -1):
            count[i] += count[i+1]
            yield arr, [bar_color for _ in range(len(arr))], comparisons, swaps, accesses
    else:
        for i in range(1, len(count)):
            count[i] += count[i-1]
            yield arr, [bar_color for _ in range(len(arr))], comparisons, swaps, accesses

    # Build output array
    src = list(reversed(range(len(arr))))
    for idx in src:
        num = arr[idx]
        out_pos = count[num - min_val] - 1
        output[out_pos] = num
        count[num - min_val] -= 1
        accesses += 1
        swaps += 1
        yield output.copy(), [bar_highlight if x == out_pos else bar_color for x in range(len(output))], comparisons, swaps, accesses

    yield output, [bar_color for _ in range(len(output))], comparisons, swaps, accesses

def radix_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    """Fixed: highlight uses loop index, not element value."""
    comparisons = swaps = accesses = 0
    if not arr:
        yield arr, [], comparisons, swaps, accesses
        return

    max_num = max(arr)
    exp = 1

    while max_num // exp > 0:
        output = [0] * len(arr)
        count = [0] * 10

        # Count pass – highlight by index
        for idx, num in enumerate(arr):
            index = (num // exp) % 10
            count[index] += 1
            comparisons += 1
            accesses += 1
            yield arr, [bar_highlight if x == idx else bar_color for x in range(len(arr))], comparisons, swaps, accesses

        if order == "Descending":
            for i in range(8, -1, -1):
                count[i] += count[i+1]
                yield arr, [bar_color for _ in range(len(arr))], comparisons, swaps, accesses
        else:
            for i in range(1, 10):
                count[i] += count[i-1]
                yield arr, [bar_color for _ in range(len(arr))], comparisons, swaps, accesses

        # Build output – highlight destination position
        src = list(reversed(range(len(arr))))
        for idx in src:
            num = arr[idx]
            digit = (num // exp) % 10
            out_pos = count[digit] - 1
            output[out_pos] = num
            count[digit] -= 1
            swaps += 1
            accesses += 1
            yield output.copy(), [bar_highlight if x == out_pos else bar_color for x in range(len(output))], comparisons, swaps, accesses

        arr = output.copy()
        exp *= 10

    yield arr, [bar_color for _ in range(len(arr))], comparisons, swaps, accesses

def bogo_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    comparisons = swaps = accesses = 0
    n = len(arr)
    if n <= 1:
        yield arr, [bar_color for _ in range(n)], comparisons, swaps, accesses
        return
        
    def is_sorted(a):
        for i in range(len(a) - 1):
            if order == "Ascending" and a[i] > a[i+1]: return False
            if order == "Descending" and a[i] < a[i+1]: return False
        return True
        
    max_iters = 500
    iters = 0
    while not is_sorted(arr) and iters < max_iters:
        iters += 1
        random.shuffle(arr)
        swaps += n
        accesses += n
        yield arr, [bar_highlight if x == random.randint(0,n-1) else bar_color for x in range(n)], comparisons, swaps, accesses
    yield arr, [bar_color for _ in range(n)], comparisons, swaps, accesses

def cocktail_shaker_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    comparisons = swaps = accesses = 0
    n = len(arr)
    swapped = True
    start = 0
    end = n - 1
    while swapped:
        swapped = False
        for i in range(start, end):
            comparisons += 1
            accesses += 2
            yield arr, [bar_highlight if x == i or x == i+1 else bar_color for x in range(n)], comparisons, swaps, accesses
            if (order == "Ascending" and arr[i] > arr[i+1]) or (order == "Descending" and arr[i] < arr[i+1]):
                arr[i], arr[i+1] = arr[i+1], arr[i]
                swaps += 1
                accesses += 2
                swapped = True
        if not swapped:
            break
        swapped = False
        end = end - 1
        for i in range(end - 1, start - 1, -1):
            comparisons += 1
            accesses += 2
            yield arr, [bar_highlight if x == i or x == i+1 else bar_color for x in range(n)], comparisons, swaps, accesses
            if (order == "Ascending" and arr[i] > arr[i+1]) or (order == "Descending" and arr[i] < arr[i+1]):
                arr[i], arr[i+1] = arr[i+1], arr[i]
                swaps += 1
                accesses += 2
                swapped = True
        start = start + 1
    yield arr, [bar_color for _ in range(n)], comparisons, swaps, accesses

def gnome_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    comparisons = swaps = accesses = 0
    n = len(arr)
    index = 0
    while index < n:
        if index == 0:
            index += 1
        if index >= n: break
        comparisons += 1
        accesses += 2
        yield arr, [bar_highlight if x == index or x == index-1 else bar_color for x in range(n)], comparisons, swaps, accesses
        if (order == "Ascending" and arr[index] >= arr[index-1]) or (order == "Descending" and arr[index] <= arr[index-1]):
            index += 1
        else:
            arr[index], arr[index-1] = arr[index-1], arr[index]
            swaps += 1
            accesses += 2
            index -= 1
    yield arr, [bar_color for _ in range(n)], comparisons, swaps, accesses

def tim_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    comparisons = swaps = accesses = 0
    n = len(arr)
    MIN_MERGE = 32
    
    def insertion_sort_tim(left, right):
        nonlocal comparisons, swaps, accesses
        for i in range(left + 1, right + 1):
            j = i
            while j > left:
                comparisons += 1
                accesses += 2
                yield arr, [bar_highlight if x == j or x == j-1 else bar_color for x in range(n)], comparisons, swaps, accesses
                if (order == "Ascending" and arr[j] < arr[j-1]) or (order == "Descending" and arr[j] > arr[j-1]):
                    arr[j], arr[j-1] = arr[j-1], arr[j]
                    swaps += 1
                    accesses += 2
                    j -= 1
                else:
                    break

    def merge_tim(l, m, r):
        nonlocal comparisons, swaps, accesses
        len1, len2 = m - l + 1, r - m
        left, right = arr[l:m+1], arr[m+1:r+1]
        accesses += len1 + len2
        i, j, k = 0, 0, l
        while i < len1 and j < len2:
            comparisons += 1
            accesses += 2
            if (order == "Ascending" and left[i] <= right[j]) or (order == "Descending" and left[i] >= right[j]):
                arr[k] = left[i]
                i += 1
            else:
                arr[k] = right[j]
                j += 1
            swaps += 1
            yield arr, [bar_highlight if x == k else bar_color for x in range(n)], comparisons, swaps, accesses
            k += 1
        while i < len1:
            arr[k] = left[i]
            swaps += 1
            accesses += 1
            yield arr, [bar_highlight if x == k else bar_color for x in range(n)], comparisons, swaps, accesses
            k += 1
            i += 1
        while j < len2:
            arr[k] = right[j]
            swaps += 1
            accesses += 1
            yield arr, [bar_highlight if x == k else bar_color for x in range(n)], comparisons, swaps, accesses
            k += 1
            j += 1

    for i in range(0, n, MIN_MERGE):
        yield from insertion_sort_tim(i, min((i + MIN_MERGE - 1), (n - 1)))
        
    size = MIN_MERGE
    while size < n:
        for left in range(0, n, 2 * size):
            mid = min((left + size - 1), (n - 1))
            right = min((left + 2 * size - 1), (n - 1))
            if mid < right:
                yield from merge_tim(left, mid, right)
        size = 2 * size
        
    yield arr, [bar_color for _ in range(n)], comparisons, swaps, accesses
