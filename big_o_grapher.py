import tkinter as tk
import threading
import sorting_algorithms

class BigOGrapher:
    def __init__(self, parent_frame, algorithm_info):
        self.frame = tk.Frame(parent_frame, bg="#2d3436")
        self.frame.pack(fill=tk.BOTH, expand=True)
        self.algorithm_info = algorithm_info
        
        lbl_title = tk.Label(self.frame, text="Empirical Big-O Grapher", bg="#2d3436", fg="white", font=("Segoe UI", 14, "bold"))
        lbl_title.pack(pady=10)
        
        ctrl_frame = tk.Frame(self.frame, bg="#2d3436")
        ctrl_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(ctrl_frame, text="Algorithm 1:", bg="#2d3436", fg="white").pack(side=tk.LEFT)
        self.algo1_var = tk.StringVar(value="Bubble Sort")
        algo1_menu = tk.OptionMenu(ctrl_frame, self.algo1_var, *list(self.algorithm_info.keys()))
        algo1_menu.config(bg="#4a5568", fg="white", highlightthickness=0)
        algo1_menu.pack(side=tk.LEFT, padx=5)
        
        tk.Label(ctrl_frame, text="Algorithm 2:", bg="#2d3436", fg="white").pack(side=tk.LEFT)
        self.algo2_var = tk.StringVar(value="Quick Sort")
        algo2_menu = tk.OptionMenu(ctrl_frame, self.algo2_var, *list(self.algorithm_info.keys()))
        algo2_menu.config(bg="#4a5568", fg="white", highlightthickness=0)
        algo2_menu.pack(side=tk.LEFT, padx=5)
        
        self.run_btn = tk.Button(ctrl_frame, text="Run Analysis", command=self.start_analysis, bg="#00b894", fg="white", relief=tk.FLAT)
        self.run_btn.pack(side=tk.LEFT, padx=15)
        
        self.status_lbl = tk.Label(ctrl_frame, text="", bg="#2d3436", fg="#fdcb6e")
        self.status_lbl.pack(side=tk.LEFT, padx=10)
        
        self.canvas = tk.Canvas(self.frame, bg="#1e1e1e", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.running = False
        
    def start_analysis(self):
        if self.running: return
        self.running = True
        self.run_btn.config(state=tk.DISABLED)
        self.canvas.delete("all")
        self.status_lbl.config(text="Running analysis... Please wait.")
        
        threading.Thread(target=self.run_tests, daemon=True).start()
        
    def run_tests(self):
        sizes = [10, 50, 100, 200, 300, 400, 500]
        results1 = []
        results2 = []
        skipped = False
        
        algo1_name = self.algo1_var.get()
        algo2_name = self.algo2_var.get()
        
        try:
            for size in sizes:
                if not self.running: break
                ops1 = self._measure_ops(algo1_name, size)
                ops2 = self._measure_ops(algo2_name, size)
                if ops1 is not None:
                    results1.append((size, ops1))
                if ops2 is not None:
                    results2.append((size, ops2))
                skipped |= ops1 is None or ops2 is None
                
            if self.running:
                self.frame.after(0, self.plot_results, sizes, results1, results2, algo1_name, algo2_name)
        except Exception as e:
            print("Error in analysis:", e)
        finally:
            self.running = False
            self.frame.after(0, lambda: self.run_btn.config(state=tk.NORMAL))
            message = "Skipped runs that reached the shuffle limit." if skipped else "Analysis complete!"
            self.frame.after(0, lambda: self.status_lbl.config(text=message))

    def _measure_ops(self, algo_name, size):
        import random
        arr = list(range(size))
        random.shuffle(arr)
        
        algo_func_map = {
            "Bubble Sort": "bubble_sort",
            "Insertion Sort": "insertion_sort",
            "Selection Sort": "selection_sort",
            "Merge Sort": "merge_sort",
            "Quick Sort": "quick_sort",
            "Heap Sort": "heap_sort",
            "Shell Sort": "shell_sort",
            "Radix Sort": "radix_sort",
            "Counting Sort": "counting_sort",
            "Bogo Sort": "bogo_sort",
            "Cocktail Shaker Sort": "cocktail_shaker_sort",
            "Gnome Sort": "gnome_sort",
            "Tim Sort": "tim_sort",
        }
        
        func_name = algo_func_map.get(algo_name)
        if not func_name: return 0
        func = getattr(sorting_algorithms, func_name, None)
        if not func: return 0
        
        generator = func(arr, ["#fff"]*size, ["#fff"])
        steps = 0
        try:
            for _ in generator:
                steps += 1
        except sorting_algorithms.BogoSortLimitReached:
            return None
        except Exception:
            pass
        return steps

    def plot_results(self, sizes, r1, r2, n1, n2):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        
        pad_x, pad_y = 60, 40
        graph_w = w - 2 * pad_x
        graph_h = h - 2 * pad_y
        
        self.canvas.create_line(pad_x, h - pad_y, w - pad_x, h - pad_y, fill="white", width=2)
        self.canvas.create_line(pad_x, pad_y, pad_x, h - pad_y, fill="white", width=2)
        
        max_size = max(sizes) if sizes else 1
        max_ops = max(max([y for x,y in r1] + [0]), max([y for x,y in r2] + [0]))
        if max_ops == 0: max_ops = 1
        
        def px(size): return pad_x + (size / max_size) * graph_w
        def py(ops): return h - pad_y - (ops / max_ops) * graph_h
        
        def plot_line(data, color):
            pts = []
            for x, y in data:
                cx, cy = px(x), py(y)
                pts.extend([cx, cy])
                self.canvas.create_oval(cx-3, cy-3, cx+3, cy+3, fill=color, outline="")
                
                # Draw Y axis grid lines at this value to show exactly what it is
                self.canvas.create_text(pad_x - 10, cy, text=str(y), fill="gray", anchor=tk.E, font=("Segoe UI", 7))
                # Draw X axis labels
                self.canvas.create_text(cx, h - pad_y + 15, text=str(x), fill="gray", font=("Segoe UI", 8))
                
            if len(pts) >= 4:
                self.canvas.create_line(pts, fill=color, width=2)
                
        plot_line(r1, "#00b894")
        plot_line(r2, "#0984e3")
            
        self.canvas.create_text(pad_x + 20, pad_y + 20, text=f"■ {n1}", fill="#00b894", anchor=tk.W, font=("Segoe UI", 10, "bold"))
        self.canvas.create_text(pad_x + 20, pad_y + 40, text=f"■ {n2}", fill="#0984e3", anchor=tk.W, font=("Segoe UI", 10, "bold"))
        
        self.canvas.create_text(w/2, h - 10, text="Array Size (N)", fill="white", font=("Segoe UI", 10))
        self.canvas.create_text(15, h/2, text="Operations\n(Steps)", fill="white", justify=tk.CENTER, font=("Segoe UI", 10))
