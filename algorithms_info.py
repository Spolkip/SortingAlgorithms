def create_algorithm_info():
        return {
            "Bubble Sort": {
                "description": "Repeatedly steps through the list, compares adjacent elements and swaps them if in wrong order.",
                "pseudocode": """procedure bubbleSort(A : list)
        n = length(A)
        repeat
            swapped = false
            for i = 1 to n-1 do
                if A[i-1] > A[i] then
                    swap(A[i-1], A[i])
                    swapped = true
                end if
            end for
            n = n - 1
        until not swapped
    end procedure""",
                "complexity": "Time: O(n²)\nSpace: O(1)",
                "best_case": "O(n) - when array is already sorted",
                "worst_case": "O(n²) - when array is reverse sorted",
                "stable": True,
                "wiki": "https://en.wikipedia.org/wiki/Bubble_sort"
            },
            "Insertion Sort": {
                "description": "Builds the final sorted array one item at a time by comparisons.",
                "pseudocode": """procedure insertionSort(A : list)
        for i = 1 to length(A)-1 do
            key = A[i]
            j = i - 1
            while j >= 0 and A[j] > key do
                A[j+1] = A[j]
                j = j - 1
            end while
            A[j+1] = key
        end for
    end procedure""",
                "complexity": "Time: O(n²)\nSpace: O(1)",
                "best_case": "O(n) - when array is already sorted",
                "worst_case": "O(n²) - when array is reverse sorted",
                "stable": True,
                "wiki": "https://en.wikipedia.org/wiki/Insertion_sort"
            },
            "Selection Sort": {
                "description": "Repeatedly finds the minimum element from unsorted part and puts it at the beginning.",
                "pseudocode": """procedure selectionSort(A : list)
        for i = 0 to length(A)-1 do
            min_idx = i
            for j = i+1 to length(A)-1 do
                if A[j] < A[min_idx] then
                    min_idx = j
                end if
            end for
            swap(A[min_idx], A[i])
        end for
    end procedure""",
                "complexity": "Time: O(n²)\nSpace: O(1)",
                "best_case": "O(n²)",
                "worst_case": "O(n²)",
                "stable": False,
                "wiki": "https://en.wikipedia.org/wiki/Selection_sort"
            },
            "Merge Sort": {
                "description": "Divides the array into halves, sorts them, and then merges the sorted halves.",
                "pseudocode": """procedure mergeSort(A : list, left, right)
        if left < right then
            mid = (left + right) / 2
            mergeSort(A, left, mid)
            mergeSort(A, mid+1, right)
            merge(A, left, mid, right)
        end if
    end procedure

    procedure merge(A : list, left, mid, right)
        // Create temporary arrays and merge
    end procedure""",
                "complexity": "Time: O(n log n)\nSpace: O(n)",
                "best_case": "O(n log n)",
                "worst_case": "O(n log n)",
                "stable": True,
                "wiki": "https://en.wikipedia.org/wiki/Merge_sort"
            },
            "Quick Sort": {
                "description": "Picks a pivot element and partitions the array around the pivot.",
                "pseudocode": """procedure quickSort(A : list, low, high)
        if low < high then
            pi = partition(A, low, high)
            quickSort(A, low, pi-1)
            quickSort(A, pi+1, high)
        end if
    end procedure

    procedure partition(A : list, low, high)
        pivot = A[high]
        i = low - 1
        for j = low to high-1 do
            if A[j] < pivot then
                i = i + 1
                swap(A[i], A[j])
            end if
        end for
        swap(A[i+1], A[high])
        return i + 1
    end procedure""",
                "complexity": "Time: O(n log n) avg\nSpace: O(log n)",
                "best_case": "O(n log n)",
                "worst_case": "O(n²)",
                "stable": False,
                "wiki": "https://en.wikipedia.org/wiki/Quicksort"
            },
            "Heap Sort": {
                "description": "Builds a heap from the array and repeatedly extracts the maximum element.",
                "pseudocode": """procedure heapSort(A : list)
        n = length(A)
        // Build heap
        for i = n/2 - 1 downto 0 do
            heapify(A, n, i)
        end for
        // Extract elements
        for i = n-1 downto 0 do
            swap(A[0], A[i])
            heapify(A, i, 0)
        end for
    end procedure

    procedure heapify(A : list, n, i)
        // Heapify subtree rooted at i
    end procedure""",
                "complexity": "Time: O(n log n)\nSpace: O(1)",
                "best_case": "O(n log n)",
                "worst_case": "O(n log n)",
                "stable": False,
                "wiki": "https://en.wikipedia.org/wiki/Heapsort"
            },
            "Shell Sort": {
                "description": "Generalization of insertion sort that allows exchange of far items.",
                "pseudocode": """procedure shellSort(A : list)
        n = length(A)
        gap = n / 2
        while gap > 0 do
            for i = gap to n-1 do
                temp = A[i]
                j = i
                while j >= gap and A[j-gap] > temp do
                    A[j] = A[j-gap]
                    j = j - gap
                end while
                A[j] = temp
            end for
            gap = gap / 2
        end while
    end procedure""",
                "complexity": "Time: O(n^(3/2))\nSpace: O(1)",
                "best_case": "O(n log n)",
                "worst_case": "O(n²)",
                "stable": False,
                "wiki": "https://en.wikipedia.org/wiki/Shellsort"
            },
            "Radix Sort": {
                "description": "Sorts signed integers from the least significant digit up, using an offset for negative keys.",
                "pseudocode": """procedure radixSort(A : list)
        offset = -min(0, minimum value in A)
        max = maximum value in A + offset
        exp = 1
        while max/exp > 0 do
            stableSortByDigit(A, exp, offset)
            exp = exp * 10
        end while
    end procedure""",
                "complexity": "Time: O(nk)\nSpace: O(n+k)",
                "best_case": "O(nk)",
                "worst_case": "O(nk)",
                "stable": True,
                "wiki": "https://en.wikipedia.org/wiki/Radix_sort"
            },
            "Counting Sort": {
                "description": "Counts occurrences to place values in order. Ranges wider than 4,096 buckets use Merge Sort.",
                "pseudocode": """procedure countingSort(A : list)
        min = minimum value in A
        width = maximum value in A - min + 1
        if width > 4096 then return mergeSort(A)
        count = array of size width initialized to 0
        output = array of size length(A)
        
        // Store count of each element
        for i = 0 to length(A)-1 do
            count[A[i] - min] = count[A[i] - min] + 1
        end for
        
        // Change count[i] to position in output
        for i = 1 to width-1 do
            count[i] = count[i] + count[i-1]
        end for
        
        // Build output array
        for i = length(A)-1 downto 0 do
            bucket = A[i] - min
            output[count[bucket]-1] = A[i]
            count[bucket] = count[bucket] - 1
        end for
    end procedure""",
                "complexity": "Time: O(n+k), or O(n log n) for the Merge Sort fallback\nSpace: O(n+k), or O(n) for the fallback",
                "best_case": "O(n+k)",
                "worst_case": "O(n+k) within the bucket limit, otherwise O(n log n)",
                "stable": True,
                "wiki": "https://en.wikipedia.org/wiki/Counting_sort"
            },
            "Bogo Sort": {
                "description": "Shuffles the array until it is sorted or reports an incomplete run after 500 shuffles.",
                "pseudocode": """procedure bogoSort(A : list)
        shuffles = 0
        while not isSorted(A) and shuffles < 500 do
            shuffle(A)
            shuffles = shuffles + 1
        end while
        if not isSorted(A) then report incomplete
    end procedure""",
                "complexity": "Time: O(n) per shuffle, up to 500 shuffles\nSpace: O(1) auxiliary, excluding animation frames",
                "best_case": "O(n)",
                "worst_case": "500 shuffles and 501 sortedness checks",
                "stable": False,
                "wiki": "https://en.wikipedia.org/wiki/Bogosort"
            },
            "Cocktail Shaker Sort": {
                "description": "A variation of Bubble Sort that sorts in both directions on each pass.",
                "pseudocode": """procedure cocktailShakerSort(A : list)
        swapped = true
        while swapped do
            swapped = false
            for i = 0 to length(A)-2 do
                if A[i] > A[i+1] then swap(A[i], A[i+1]); swapped = true
            end for
            if not swapped then break
            swapped = false
            for i = length(A)-2 downto 0 do
                if A[i] > A[i+1] then swap(A[i], A[i+1]); swapped = true
            end for
        end while
    end procedure""",
                "complexity": "Time: O(n²)\nSpace: O(1)",
                "best_case": "O(n)",
                "worst_case": "O(n²)",
                "stable": True,
                "wiki": "https://en.wikipedia.org/wiki/Cocktail_shaker_sort"
            },
            "Gnome Sort": {
                "description": "Similar to insertion sort but moving elements to their proper place by a series of swaps.",
                "pseudocode": """procedure gnomeSort(A : list)
        pos = 0
        while pos < length(A) do
            if pos == 0 or A[pos] >= A[pos-1] then
                pos = pos + 1
            else
                swap(A[pos], A[pos-1])
                pos = pos - 1
            end if
        end while
    end procedure""",
                "complexity": "Time: O(n²)\nSpace: O(1)",
                "best_case": "O(n)",
                "worst_case": "O(n²)",
                "stable": True,
                "wiki": "https://en.wikipedia.org/wiki/Gnome_sort"
            },
            "Tim Sort": {
                "description": "A hybrid sorting algorithm derived from merge sort and insertion sort (Python's built-in).",
                "pseudocode": """procedure timSort(A : list)
        for i = 0 to length(A)-1 by 32 do
            insertionSort(A, i, min(i+31, length(A)-1))
        end for
        size = 32
        while size < length(A) do
            for left = 0 to length(A)-1 by 2*size do
                mid = left + size - 1
                right = min(left + 2*size - 1, length(A)-1)
                if mid < right then merge(A, left, mid, right)
            end for
            size = 2 * size
        end while
    end procedure""",
                "complexity": "Time: O(n log n)\nSpace: O(n)",
                "best_case": "O(n)",
                "worst_case": "O(n log n)",
                "stable": True,
                "wiki": "https://en.wikipedia.org/wiki/Timsort"
            }
        }

algorithm_info = create_algorithm_info()
