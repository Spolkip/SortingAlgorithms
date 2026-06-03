def get_custom_sort(code_string):
    """
    Executes the user's custom code and attempts to extract a function named 'custom_sort'.
    Returns (success, result).
    If success is True, result is the custom_sort function.
    If success is False, result is the error message.
    """
    namespace = {}
    try:
        # Wrap in a try-except to catch syntax errors and compilation issues.
        # Note: In a production web app this would be highly insecure. 
        # But this is a local desktop application, so it's just as secure as running python scripts.
        exec(code_string, namespace)
    except Exception as e:
        return False, f"Code Execution Error:\n{str(e)}"
    
    if "custom_sort" not in namespace:
        return False, "Error: You must define a function named 'custom_sort'."
        
    func = namespace["custom_sort"]
    if not callable(func):
        return False, "Error: 'custom_sort' is not a function."
        
    return True, func

DEFAULT_CUSTOM_CODE = '''def custom_sort(arr, bar_color, bar_highlight, order="Ascending", log_callback=None):
    """
    Write your own sorting algorithm here!
    You must yield the array state so it can be animated.
    Yield format: (array_state, colors, comparisons, swaps, accesses)
    """
    comparisons = swaps = accesses = 0
    n = len(arr)
    
    # Example: A very simple slow sort
    for i in range(n):
        for j in range(i+1, n):
            comparisons += 1
            accesses += 2
            # Yield before swap
            yield arr, [bar_highlight if x == i or x == j else bar_color for x in range(n)], comparisons, swaps, accesses
            
            if (order == "Ascending" and arr[i] > arr[j]) or (order == "Descending" and arr[i] < arr[j]):
                arr[i], arr[j] = arr[j], arr[i]
                swaps += 1
                accesses += 2
                
            # Yield after swap
            yield arr, [bar_highlight if x == i or x == j else bar_color for x in range(n)], comparisons, swaps, accesses
            
    # Final yield
    yield arr, [bar_color for _ in range(n)], comparisons, swaps, accesses
'''
