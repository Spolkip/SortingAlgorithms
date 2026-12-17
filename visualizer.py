import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
import random
import time
import colorsys
import math
import webbrowser
from collections import deque
from constants import *
from record_sorting import SortingRecorder
from sorting_algorithms import *
from sound_manager import SoundManager
from replay_manager import ReplayManager
from stats_exporter import StatsExporter
from tournament import run_tournament

class SortingVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Sorting Algorithm Visualizer")
        self.root.config(bg=BG_COLOR)
        self.root.geometry("1400x900")
        self.root.minsize(900, 600)

        # Initialize all variables first
        self.selected_algo = tk.StringVar()
        self.speed_scale = tk.IntVar(value=100)
        self.data_size = tk.IntVar(value=30)
        self.show_positions = tk.BooleanVar(value=True)
        self.order_var = tk.StringVar(value="Ascending")
        self.viz_mode = tk.StringVar(value="Bars")
        self.step_mode = tk.BooleanVar(value=False)
        self.theme_mode = tk.StringVar(value="Dark")

        # Import and set algorithm info
        from algorithms_info import algorithm_info
        self.algorithm_info = algorithm_info

        # Initialize other state variables
        self.data = []
        self.original_data = []
        self.sorting = False
        self.paused = False
        self.stop_sorting = False
        self.continue_logging = True
        self.after_id = None
        self.recorder = SortingRecorder()
        self.current_generator = None
        self.comparison_algorithms = []
        self.comparison_mode = False
        self.step_history = deque(maxlen=100)
        self.pseudocode_highlights = {}
        self._pseudocode_step = 0

        self.sound_manager = SoundManager()
        self.replay_manager = ReplayManager()
        self.stats_exporter = StatsExporter()
        self.replaying = False

        # Now setup the UI
        from ui_setup import setup_ui
        setup_ui(self)

        # Bind window resize
        self.root.bind("<Configure>", self._on_configure)
        self._resize_after_id = None

        # Final initialization
        self.generate_array("random")
        self.root.after(100, self.initial_redraw)
        self.update_theme()
        
        # Keyboard shortcuts
        self.root.bind("<space>", lambda e: self.toggle_pause())
        self.root.bind("s", lambda e: self.step_forward() if self.step_mode.get() else None)
        self.root.bind("r", lambda e: self.reset())
        self.root.bind("g", lambda e: self.generate_special_array("random"))
        for i in range(1, 10):
            # bind 1-9 to select algorithm
            self.root.bind(str(i), lambda e, idx=i: self._select_algo_by_index(idx - 1))
            
        # Canvas Drag and Drop setup
        self.canvas.bind("<ButtonPress-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
        self.drag_start_idx = None

    def _select_algo_by_index(self, index):
        algos = list(self.algorithm_info.keys())
        if index < len(algos):
            self.selected_algo.set(algos[index])
            self.update_algorithm_info()

    # ── Resize handling ───────────────────────────────────────────────────────
    def _on_configure(self, event):
        """Debounced resize handler — only redraws after resizing settles."""
        if event.widget is not self.root:
            return
        if self._resize_after_id:
            self.root.after_cancel(self._resize_after_id)
        self._resize_after_id = self.root.after(80, self._do_resize)

    def _do_resize(self):
        self._resize_after_id = None
        if hasattr(self, 'canvas'):
            self.redraw_silent()

    def on_window_resize(self, event):
        """Legacy compatibility."""
        if hasattr(self, 'canvas'):
            self.redraw_silent()

    # ── Theme ─────────────────────────────────────────────────────────────────
    def update_theme(self):
        theme = self.theme_mode.get()
        if theme == "Light":
            bg, control_bg, text_color, console_bg, console_text = "#f0f4f8", "#dde3ea", "#1a1a2e", "#ffffff", "#1a1a2e"
        elif theme == "Dracula":
            bg, control_bg, text_color, console_bg, console_text = "#282a36", "#44475a", "#f8f8f2", "#21222c", "#f8f8f2"
        elif theme == "Solarized Dark":
            bg, control_bg, text_color, console_bg, console_text = "#002b36", "#073642", "#839496", "#001f27", "#839496"
        elif theme == "Solarized Light":
            bg, control_bg, text_color, console_bg, console_text = "#fdf6e3", "#eee8d5", "#657b83", "#fdf6e3", "#657b83"
        elif theme == "Monokai":
            bg, control_bg, text_color, console_bg, console_text = "#272822", "#3e3d32", "#f8f8f2", "#1e1f1c", "#f8f8f2"
        else: # Dark (default)
            bg, control_bg, text_color, console_bg, console_text = "#2d3436", "#636e72", "#ffffff", "#1e1e1e", "#e0e0e0"

        self._apply_theme_recursive(self.root, bg, control_bg, text_color)

        # Specific widget overrides
        if hasattr(self, 'canvas'):
            self.canvas.config(bg=bg)
        if hasattr(self, 'complexity_canvas'):
            self.complexity_canvas.config(bg=bg)
        if hasattr(self, 'console'):
            self.console.config(bg=console_bg, fg=console_text)
            # Reconfigure tags
            self.console.tag_config('info', foreground=console_text)
            self.console.tag_config('error', foreground='#ff7675')
            self.console.tag_config('success', foreground='#55efc4' if 'Light' not in theme else '#00b894')
            self.console.tag_config('warning', foreground='#fdcb6e' if 'Light' not in theme else '#e17055')
            self.console.tag_config('highlight', foreground='#74b9ff' if 'Light' not in theme else '#0984e3')
        if hasattr(self, 'pseudocode_text'):
            self.pseudocode_text.config(bg=console_bg, fg=console_text)
        if hasattr(self, 'complexity_text'):
            self.complexity_text.config(bg=console_bg, fg=console_text)

    def _apply_theme_recursive(self, widget, bg, control_bg, text_color):
        """Recursively apply theme colours to all widgets."""
        try:
            cls = widget.__class__.__name__
            if cls in ("Frame", "LabelFrame"):
                current = widget.cget("bg")
                if current in ("#636e72", CONTROL_BG, "#dde3ea"):
                    widget.config(bg=control_bg)
                else:
                    widget.config(bg=bg)
            elif cls == "Label":
                widget.config(bg=bg, fg=text_color)
            elif cls == "Checkbutton":
                widget.config(bg=control_bg, fg=text_color,
                               selectcolor=control_bg, activebackground=control_bg)
            elif cls == "Button":
                widget.config(fg="white")  # keep button colours intact
        except tk.TclError:
            pass
        for child in widget.winfo_children():
            self._apply_theme_recursive(child, bg, control_bg, text_color)

    def toggle_theme(self):
        themes = ["Dark", "Light", "Dracula", "Solarized Dark", "Solarized Light", "Monokai"]
        current = getattr(self, "current_theme", "Dark")
        try:
            idx = (themes.index(current) + 1) % len(themes)
        except ValueError:
            idx = 0
        next_theme = themes[idx]
        self.current_theme = next_theme
        self.theme_mode.set(next_theme)
        self.update_theme()
        self.log_to_console(f"Theme switched to {next_theme}", level="highlight")
        self.redraw_silent()

    def load_image_prompt(self):
        from tkinter import filedialog
        import image_processor
        filepath = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")])
        if not filepath: return
        
        self.log_to_console(f"Loading image... {filepath}")
        pixels, size = image_processor.load_image(filepath, size=64)
        if pixels is None:
            self.log_to_console(f"Failed to load image: {size}", level="error")
            return
            
        self.viz_mode.set("Image Pixels")
        self.image_size = size
        self.data = image_processor.scramble_pixels(pixels)
        self.original_data = self.data.copy()
        self.draw_bars(self.data, ["#ffffff"]*len(self.data))
        self.log_to_console(f"Image loaded and scrambled (64x64 pixels).")

    # ── Array generation ──────────────────────────────────────────────────────
    def handle_array_generation(self, pattern):
        if pattern == "Custom":
            self.generate_custom_array()
        else:
            self.generate_special_array(pattern.lower().replace(" ", "_"))

    def generate_custom_array(self):
        input_str = simpledialog.askstring("Custom Array",
                                          "Enter comma-separated numbers:",
                                          parent=self.root)
        if input_str:
            try:
                self.data = [int(x.strip()) for x in input_str.split(",")]
                self.original_data = self.data.copy()
                self.data_size.set(len(self.data))
                self.draw_bars(self.data, [BAR_COLOR for _ in range(len(self.data))])
                self.log_to_console(f"Loaded custom array with {len(self.data)} elements")
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers separated by commas")

    def generate_array(self, pattern):
        """Alias for backward compatibility."""
        self.generate_special_array(pattern)

    def generate_special_array(self, pattern):
        if pattern == "Custom":
            self.generate_custom_array()
            return
        size = self.data_size.get()
        if pattern == "sorted":
            self.data = list(range(1, size + 1))
        elif pattern == "reversed":
            self.data = list(range(size, 0, -1))
        elif pattern == "nearly_sorted":
            self.data = list(range(1, size + 1))
            for _ in range(max(1, size // 10)):
                i, j = random.sample(range(size), 2)
                self.data[i], self.data[j] = self.data[j], self.data[i]
        elif pattern == "few_unique":
            unique_values = random.sample(range(1, 100), min(5, size // 2))
            self.data = [random.choice(unique_values) for _ in range(size)]
        else:  # random
            self.data = [random.randint(1, 100) for _ in range(size)]

        self.original_data = self.data.copy()
        self.draw_bars(self.data, [BAR_COLOR for _ in range(len(self.data))])
        self.log_to_console(f"Generated {pattern.replace('_', ' ')} array with {size} elements")

    # ── Algorithm info ────────────────────────────────────────────────────────
    def show_algorithm_info(self):
        algo = self.selected_algo.get()
        info = self.algorithm_info.get(algo, {})
        description    = info.get('description', '')
        complexity     = info.get('complexity', '').split('\n')
        time_complexity  = complexity[0] if len(complexity) > 0 else ''
        space_complexity = complexity[1] if len(complexity) > 1 else ''
        best_case  = info.get('best_case', '')
        worst_case = info.get('worst_case', '')
        stable = 'Yes' if info.get('stable', False) else 'No'
        message = (
            f"{algo}\n\n"
            f"Description:\n{description}\n\n"
            f"Time Complexity: {time_complexity}\n"
            f"Space Complexity: {space_complexity}\n\n"
            f"Best Case: {best_case}\n"
            f"Worst Case: {worst_case}\n"
            f"Stable: {stable}"
        )
        messagebox.showinfo(f"{algo} Information", message)

    def update_algorithm_info(self):
        algo = self.selected_algo.get()
        info = self.algorithm_info.get(algo, {})

        self.pseudocode_text.config(state='normal')
        self.pseudocode_text.delete(1.0, tk.END)
        self.pseudocode_text.insert(tk.END, info.get("pseudocode", "Select an algorithm"))
        self.pseudocode_text.config(state='disabled')

        self.complexity_text.config(state='normal')
        self.complexity_text.delete(1.0, tk.END)
        self.complexity_text.insert(tk.END, info.get("complexity", ""))
        self.complexity_text.config(state='disabled')

        complexity = info.get('complexity', '')
        first_line = complexity.split('\n')[0] if '\n' in complexity else complexity
        self.complexity_label.config(text=f"O(n): {first_line}")
        self._pseudocode_step = 0

    def open_wiki(self):
        algo = self.selected_algo.get()
        info = self.algorithm_info.get(algo, {})
        url = info.get("wiki")
        if url:
            webbrowser.open(url)

    def add_resize_handle(self, parent):
        """Adds a drag-to-resize handle to a container."""
        resize_handle = tk.Frame(parent, bg=CONSOLE_DRAG_HANDLE_COLOR,
                               height=RESIZE_HANDLE_HEIGHT, cursor="sb_v_double_arrow")
        resize_handle.pack(side=tk.BOTTOM, fill=tk.X)

        def start_resize(event):
            resize_handle._start_height = parent.winfo_height()
            resize_handle._start_y = event.y_root

        def do_resize(event):
            if hasattr(resize_handle, '_start_height'):
                delta = event.y_root - resize_handle._start_y
                new_height = max(80, resize_handle._start_height + delta)
                parent.config(height=new_height)

        resize_handle.bind("<ButtonPress-1>", start_resize)
        resize_handle.bind("<B1-Motion>", do_resize)
        resize_handle.bind("<ButtonRelease-1>",
                           lambda e: (resize_handle.__dict__.pop('_start_height', None),
                                      resize_handle.__dict__.pop('_start_y', None)))

    # ── Canvas Interaction ────────────────────────────────────────────────────
    def get_index_from_x(self, x):
        if not hasattr(self, 'data') or not self.data: return None
        n = len(self.data)
        c_width = self.canvas.winfo_width()
        mode = self.viz_mode.get()
        if mode in ("Bars", "Rainbow Bars", "Color Gradient"):
            bar_width = c_width / n
            idx = int(x / bar_width)
            if 0 <= idx < n:
                return idx
        elif mode in ("Dots", "Lines"):
            idx = int(x / (c_width / n))
            if 0 <= idx < n:
                return idx
        return None

    def on_canvas_click(self, event):
        if self.sorting or self.replaying: return
        self.drag_start_idx = self.get_index_from_x(event.x)

    def on_canvas_drag(self, event):
        if self.sorting or self.replaying or self.drag_start_idx is None: return
        idx = self.get_index_from_x(event.x)
        if idx is not None and idx != self.drag_start_idx:
            # swap
            self.data[self.drag_start_idx], self.data[idx] = self.data[idx], self.data[self.drag_start_idx]
            self.drag_start_idx = idx
            self.draw_bars(self.data, [BAR_COLOR for _ in range(len(self.data))])

    def on_canvas_release(self, event):
        self.drag_start_idx = None
        if not self.sorting and not self.replaying:
            self.original_data = self.data.copy()

    # ── Drawing ───────────────────────────────────────────────────────────────
    def draw_bars(self, array, color_array, split_index=None, split_total=None):
        tag = "all" if split_index is None else f"split_{split_index}"
        self.canvas.delete(tag)
        if not array:
            return

        c_width  = self.canvas.winfo_width()
        c_height = self.canvas.winfo_height()

        if c_width < 10: c_width = 800
        if c_height < 10: c_height = 400

        x_offset = 0
        if split_total is not None and split_total > 1:
            section_width = c_width / split_total
            x_offset = split_index * section_width
            c_width = section_width
            # draw divider line if first split
            if split_index == 0:
                self.canvas.create_line(section_width, 0, section_width, c_height, fill="#636e72", dash=(4,4), tags="split_0")

        mode = self.viz_mode.get()
        if mode != "Image Pixels":
            values = [value if isinstance(value, int) else float(value) for value in array]
            baseline = min(0, min(values))
            span = max(values) - baseline or 1
            normalized_data = [(value - baseline) / span for value in values]

        if mode == "Bars":
            n = len(array)
            bar_width = c_width / n
            spacing = max(1, int(bar_width * 0.08))
            for i, height in enumerate(normalized_data):
                x0 = x_offset + i * bar_width + spacing
                y0 = c_height - height * (c_height - 20)
                x1 = x_offset + (i + 1) * bar_width - spacing
                y1 = c_height
                self.canvas.create_rectangle(x0, y0, x1, y1,
                                             fill=color_array[i], outline="", tags=tag)
                if self.show_positions.get() and n <= 50 and bar_width > 20:
                    font_size = max(7, min(11, int(bar_width / 3)))
                    self.canvas.create_text(
                        (x0 + x1) / 2, y0 - 2,
                        text=str(array[i]),
                        fill=TEXT_COLOR,
                        font=("Arial", font_size),
                        anchor="s", tags=tag
                    )

        elif mode == "Dots":
            n = len(array)
            radius = max(2, min(6, int(c_width / n / 2)))
            for i, height in enumerate(normalized_data):
                cx = x_offset + (i + 0.5) * (c_width / n)
                cy = c_height - height * (c_height - 20)
                self.canvas.create_oval(
                    cx - radius, cy - radius,
                    cx + radius, cy + radius,
                    fill=color_array[i], outline="", tags=tag
                )
                if i > 0:
                    prev_cx = x_offset + (i - 0.5) * (c_width / n)
                    prev_cy = c_height - normalized_data[i-1] * (c_height - 20)
                    self.canvas.create_line(prev_cx, prev_cy, cx, cy,
                                            fill=color_array[i], width=1, tags=tag)

        elif mode == "Lines":
            n = len(array)
            points = []
            for i, height in enumerate(normalized_data):
                x = x_offset + (i + 0.5) * (c_width / n)
                y = c_height - height * (c_height - 20)
                points.extend([x, y])
            if len(points) >= 4:
                self.canvas.create_line(points, fill=BAR_COLOR, width=2, tags=tag)

        elif mode == "Color Gradient":
            n = len(array)
            w = c_width / n
            for i, height in enumerate(normalized_data):
                x0 = x_offset + i * w
                x1 = x_offset + (i + 1) * w
                hue = height * 120
                color = self.hsv_to_hex(hue, 1.0, 1.0)
                self.canvas.create_rectangle(x0, 0, x1, c_height,
                                             fill=color, outline="", tags=tag)

        elif mode == "Rainbow Bars":
            n = len(array)
            bar_width = c_width / n
            spacing = max(1, int(bar_width * 0.08))
            for i, height in enumerate(normalized_data):
                x0 = x_offset + i * bar_width + spacing
                y0 = c_height - height * (c_height - 20)
                x1 = x_offset + (i + 1) * bar_width - spacing
                y1 = c_height
                if color_array[i] == BAR_HIGHLIGHT:
                    color = BAR_HIGHLIGHT
                else:
                    hue = height * 300
                    color = self.hsv_to_hex(hue, 0.8, 0.9)
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="", tags=tag)


        elif mode == "Image Pixels":
            n = len(array)
            # Find the size of the square
            import math
            size = int(math.sqrt(n))
            
            # If not a perfect square, just draw a 1D strip of pixels
            if size * size != n:
                w = c_width / n
                for i, p in enumerate(array):
                    x0 = x_offset + i * w
                    x1 = x_offset + (i + 1) * w
                    try:
                        color = f"#{p.r:02x}{p.g:02x}{p.b:02x}"
                    except:
                        color = BAR_COLOR
                    self.canvas.create_rectangle(x0, 0, x1, c_height, fill=color, outline="", tags=tag)
            else:
                # 2D Grid
                px_w = c_width / size
                px_h = c_height / size
                for idx, p in enumerate(array):
                    row = idx // size
                    col = idx % size
                    x0 = x_offset + col * px_w
                    y0 = row * px_h
                    x1 = x_offset + (col + 1) * px_w
                    y1 = (row + 1) * px_h
                    try:
                        color = f"#{p.r:02x}{p.g:02x}{p.b:02x}"
                    except:
                        color = BAR_COLOR
                    self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="", tags=tag)

        elif mode == "Circular":
            n = len(array)
            cx, cy = x_offset + c_width / 2, c_height / 2
            max_radius = min(c_width/2, c_height/2) - 20
            
            for i, height in enumerate(normalized_data):
                angle = (i / n) * 2 * math.pi - math.pi / 2
                radius = 20 + height * max_radius
                
                x0, y0 = cx, cy
                x1 = cx + math.cos(angle) * radius
                y1 = cy + math.sin(angle) * radius
                
                width = max(1, 4 - (n / 50))
                self.canvas.create_line(x0, y0, x1, y1, fill=color_array[i], width=width, tags=tag)

        elif mode == "Isometric 3D":
            n = len(array)
            if n > 0:
                block_w = min(c_width * 0.8 / n, 20)
                if block_w < 2: block_w = 2
                
                # Starting position for the very first block
                start_x = x_offset + (c_width - n * block_w) / 2
                start_y = c_height / 2 - (n * block_w * 0.5) / 2 + 50
                
                for i, height in enumerate(normalized_data):
                    # Isometric steps: right-down
                    iso_x = start_x + i * block_w
                    iso_y = start_y + i * block_w * 0.5
                    
                    bar_h = height * (c_height - 100) + 5
                    
                    x = iso_x
                    y = iso_y
                    w = block_w
                    d = block_w # depth
                    
                    # Colors
                    base = color_array[i]
                    
                    # Front face
                    self.canvas.create_polygon(
                        x, y, 
                        x, y - bar_h, 
                        x + w, y + w*0.5 - bar_h, 
                        x + w, y + w*0.5, 
                        fill=base, outline="#111111", tags=tag
                    )
                    
                    # Right face
                    self.canvas.create_polygon(
                        x + w, y + w*0.5, 
                        x + w, y + w*0.5 - bar_h, 
                        x + w + d, y + w*0.5 - d*0.5 - bar_h, 
                        x + w + d, y + w*0.5 - d*0.5, 
                        fill=base, stipple="gray50", outline="#111111", tags=tag
                    )
                    
                    # Top face
                    self.canvas.create_polygon(
                        x, y - bar_h, 
                        x + w, y + w*0.5 - bar_h, 
                        x + w + d, y + w*0.5 - d*0.5 - bar_h, 
                        x + d, y - d*0.5 - bar_h, 
                        fill=base, stipple="gray25", outline="#111111", tags=tag
                    )

        # Draw complexity graph
        self.draw_complexity_graph()
        self.root.update_idletasks()

    def draw_complexity_graph(self):
        self.complexity_canvas.delete("all")
        width  = self.complexity_canvas.winfo_width()
        height = self.complexity_canvas.winfo_height()
        if width < 10 or height < 10:
            return

        ax_color = "white" if self.theme_mode.get() == "Dark" else "#333333"

        # Axes
        self.complexity_canvas.create_line(30, height-25, width-10, height-25, fill=ax_color)
        self.complexity_canvas.create_line(30, height-25, 30, 10, fill=ax_color)

        # Labels
        self.complexity_canvas.create_text(18, height//2, text="O", fill=ax_color, angle=90)
        self.complexity_canvas.create_text(width//2, height-10, text="n", fill=ax_color)

        n = max(len(self.data), 2)
        x_scale = (width - 45) / n
        y_scale = (height - 40) / 100

        def safe_y(val):
            return height - 25 - min(val, 100) * y_scale

        # O(n²)
        pts = []
        for i in range(1, n + 1):
            pts.append((30 + i * x_scale, safe_y((i**2) / (n**2) * 100)))
        self.complexity_canvas.create_line(pts, fill="#e74c3c", width=2)

        # O(n log n)
        pts = []
        for i in range(1, n + 1):
            pts.append((30 + i * x_scale,
                        safe_y((i * math.log2(i + 1)) / (n * math.log2(n + 1)) * 100)))
        self.complexity_canvas.create_line(pts, fill="#3498db", width=2)

        # O(n)
        pts = []
        for i in range(1, n + 1):
            pts.append((30 + i * x_scale, safe_y(i / n * 100)))
        self.complexity_canvas.create_line(pts, fill="#2ecc71", width=2)

        # Legend
        algo       = self.selected_algo.get()
        complexity = self.algorithm_info.get(algo, {}).get("complexity", "O(n²)").split("\n")[0]
        if "O(n²)" in complexity:
            color = "#e74c3c"
        elif "O(n log n)" in complexity:
            color = "#3498db"
        else:
            color = "#2ecc71"

        self.complexity_canvas.create_text(
            width - 5, 12, text=f"Current: {complexity}",
            fill=color, anchor=tk.NE, font=("Arial", 8)
        )
        # Mini legend
        for i, (label, col) in enumerate([("O(n²)", "#e74c3c"),
                                           ("O(n log n)", "#3498db"),
                                           ("O(n)", "#2ecc71")]):
            self.complexity_canvas.create_line(width-90, 26+i*12,
                                               width-78, 26+i*12, fill=col, width=2)
            self.complexity_canvas.create_text(width-75, 26+i*12,
                                               text=label, fill=col, anchor=tk.W,
                                               font=("Arial", 7))

    # ── Console ───────────────────────────────────────────────────────────────
    def log_to_console(self, message, level="info"):
        self.console.config(state='normal')
        timestamp = time.strftime("%H:%M:%S", time.localtime())
        self.console.insert(tk.END, f"[{timestamp}] ", "info")
        self.console.insert(tk.END, f"{message}\n", level)
        self.console.see(tk.END)
        self.console.config(state='disabled')
        self.root.update_idletasks()

    # ── Redraw helpers ────────────────────────────────────────────────────────
    def initial_redraw(self):
        if hasattr(self, 'data'):
            self.redraw_silent()

    def redraw_silent(self):
        """Redraw without logging."""
        if hasattr(self, 'data') and self.data:
            color_array = [BAR_COLOR for _ in range(len(self.data))]
            self.draw_bars(self.data, color_array)

    def redraw(self):
        """Public redraw (called by checkboxes, etc.) — no console spam."""
        self.redraw_silent()

    # ── Sorting control ───────────────────────────────────────────────────────
    def start_sorting(self):
        if self.sorting and not self.paused:
            self.log_to_console("Sorting already in progress")
            return
        if not self.data:
            self.log_to_console("No data to sort — generate an array first")
            return
        if self.paused:
            self.toggle_pause()
            return

        self.original_data = self.data.copy()
        self.sorting = True
        self.paused = False
        self.stop_sorting = False
        self.continue_logging = True
        self.recorder.start_recording()
        self.replay_manager.start()
        self.step_history.clear()
        self._pseudocode_step = 0

        algo  = self.selected_algo.get()
        speed = max(1, 1000 - self.speed_scale.get())

        self.log_to_console(f"Starting {algo} ({self.order_var.get()}) on {len(self.data)} elements")

        algorithm_map = {
            "Bubble Sort":    bubble_sort,
            "Insertion Sort": insertion_sort,
            "Selection Sort": selection_sort,
            "Merge Sort":     merge_sort,
            "Quick Sort":     quick_sort,
            "Heap Sort":      heap_sort,
            "Shell Sort":     shell_sort,
            "Radix Sort":     radix_sort,
            "Counting Sort":  counting_sort,
        }

        if algo == "Custom Sort" and hasattr(self, 'custom_sort_func'):
            generator = self.custom_sort_func(self.data, BAR_COLOR, BAR_HIGHLIGHT, self.order_var.get(), self.get_logger())
        elif algo in algorithm_map:

            try:
                generator = algorithm_map[algo](
                    self.data,
                    BAR_COLOR,
                    BAR_HIGHLIGHT,
                    self.order_var.get(),
                    self.get_logger()
                )
                self.current_generator = generator
                if self.step_mode.get():
                    self.log_to_console("Step mode — use Step / Back buttons")
                else:
                    self.animate(generator, speed, algo)
            except Exception as e:
                self.log_to_console(f"Error starting sort: {e}", level="error")
                self.sorting = False
        else:
            self.sorting = False
            self.log_to_console("Error: Unknown algorithm selected", level="error")

    def toggle_pause(self):
        if not self.sorting:
            return
        self.paused = not self.paused
        if self.paused:
            self.log_to_console("Sorting paused")
            if self.after_id:
                self.root.after_cancel(self.after_id)
                self.after_id = None
        else:
            self.log_to_console("Resuming sorting")
            if not self.step_mode.get():
                speed = max(1, 1000 - self.speed_scale.get())
                self.animate(self.current_generator, speed, self.selected_algo.get())

    def animate(self, generator, speed, algo):
        if self.stop_sorting or not self.sorting or self.paused:
            return
        try:
            arr, color_array, comparisons, swaps, accesses = next(generator)
            self.step_history.append((self.data.copy(),
                                      [BAR_COLOR for _ in range(len(self.data))]))
            
            # Record for replay
            self.replay_manager.record(arr, color_array)
            
            # Play sound for highlighted elements
            if self.sound_manager.enabled:
                max_v = max(arr) if arr else 1
                for idx, c in enumerate(color_array):
                    if c == BAR_HIGHLIGHT:
                        self.sound_manager.play(arr[idx], max_value=max_v)
                        break

            self.data = arr.copy()
            self.draw_bars(arr, color_array)
            self.update_variable_tracker(generator)
            if hasattr(self, 'timeline_scale'):
                self.timeline_scale.config(to=len(self.replay_manager.frames)-1)
                self.timeline_scale.set(len(self.replay_manager.frames)-1)

            self.recorder.update_stats(comparisons, swaps, accesses)
            self.update_info_labels(
                self.recorder.get_elapsed_time(),
                self.recorder.comparisons,
                self.recorder.swaps,
                self.recorder.accesses
            )
            if not self.step_mode.get():
                # Read speed dynamically so slider changes take effect mid-sort
                current_speed = max(1, 1000 - self.speed_scale.get())
                self.after_id = self.root.after(
                    current_speed,
                    lambda: self.animate(generator, current_speed, algo)
                )
        except StopIteration:
            self.sorting = False
            self.paused  = False
            self.after_id = None
            self.replay_manager.stop()
            self.draw_bars(self.data, [BAR_COLOR for _ in range(len(self.data))])
            elapsed = self.recorder.get_elapsed_time()
            self.log_to_console(f"{algo} completed in {elapsed:.2f}s")
            self.log_to_console(
                f"Comparisons: {self.recorder.comparisons}, "
                f"Swaps: {self.recorder.swaps}, "
                f"Accesses: {self.recorder.accesses}"
            )
            self.stats_exporter.record(
                algorithm=algo, order=self.order_var.get(),
                array_size=len(self.data), time_s=elapsed,
                comparisons=self.recorder.comparisons,
                swaps=self.recorder.swaps, accesses=self.recorder.accesses
            )
        except Exception as e:
            self.log_to_console(f"Animation error: {e}")
            self.sorting = False

    # ── Step mode ─────────────────────────────────────────────────────────────
    def step_forward(self):
        """Advance one step. Works whenever sorting is active + step_mode on."""
        if not self.step_mode.get():
            self.log_to_console("Enable Step Mode first")
            return
        if not self.sorting:
            self.log_to_console("Start sorting first")
            return
        if not self.current_generator:
            return

        try:
            arr, color_array, comparisons, swaps, accesses = next(self.current_generator)
            self.step_history.append((self.data.copy(),
                                      [BAR_COLOR for _ in range(len(self.data))]))
            self.data = arr.copy()
            self.draw_bars(arr, color_array)
            self.update_variable_tracker(self.current_generator)
            if hasattr(self, 'timeline_scale'):
                self.timeline_scale.config(to=len(self.replay_manager.frames)-1)
                self.timeline_scale.set(len(self.replay_manager.frames)-1)

            self.recorder.update_stats(comparisons, swaps, accesses)
            self.update_info_labels(
                self.recorder.get_elapsed_time(),
                self.recorder.comparisons,
                self.recorder.swaps,
                self.recorder.accesses
            )
            self.highlight_pseudocode_step()
        except StopIteration:
            self.sorting = False
            self.paused  = False
            self.draw_bars(self.data, [BAR_COLOR for _ in range(len(self.data))])
            self.log_to_console(f"{self.selected_algo.get()} completed!")

    def step_backward(self):
        if not self.step_history: return
        
        self.data, color_array = self.step_history.pop()
        self.draw_bars(self.data, color_array)
        self.log_to_console("Stepped backward one step")
        self.highlight_pseudocode_step(backward=True)
        
        target_step = len(self.step_history)
        
        from sorting_algorithms import (
            bubble_sort, insertion_sort, selection_sort, merge_sort,
            quick_sort, heap_sort, shell_sort, counting_sort, radix_sort,
            bogo_sort, cocktail_shaker_sort, gnome_sort, tim_sort
        )
        
        algorithm_map = {
            "Bubble Sort":    bubble_sort,
            "Insertion Sort": insertion_sort,
            "Selection Sort": selection_sort,
            "Merge Sort":     merge_sort,
            "Quick Sort":     quick_sort,
            "Heap Sort":      heap_sort,
            "Shell Sort":     shell_sort,
            "Radix Sort":     radix_sort,
            "Counting Sort":  counting_sort,
            "Bogo Sort":      bogo_sort,
            "Cocktail Shaker Sort": cocktail_shaker_sort,
            "Gnome Sort":     gnome_sort,
            "Tim Sort":       tim_sort
        }
        algo = self.selected_algo.get()
        if algo == "Custom Sort" and hasattr(self, 'custom_sort_func'):
            self.current_generator = self.custom_sort_func(self.original_data.copy(), BAR_COLOR, BAR_HIGHLIGHT, self.order_var.get(), self.get_logger())
        elif algo in algorithm_map:
            self.current_generator = algorithm_map[algo](self.original_data.copy(), BAR_COLOR, BAR_HIGHLIGHT, self.order_var.get(), self.get_logger())
        else:
            return
            
        # Fast forward
        for _ in range(target_step):
            try:
                next(self.current_generator)
            except StopIteration:
                break

    def highlight_pseudocode_step(self, backward=False):
        """Highlight the current pseudocode line."""
        try:
            self.pseudocode_text.config(state='normal')
            self.pseudocode_text.tag_remove("highlight", "1.0", tk.END)

            total_lines = int(self.pseudocode_text.index(tk.END).split('.')[0]) - 1
            if total_lines < 1:
                return

            if backward:
                self._pseudocode_step = max(0, self._pseudocode_step - 1)
            else:
                self._pseudocode_step = (self._pseudocode_step + 1) % total_lines

            line_no = self._pseudocode_step + 1
            self.pseudocode_text.tag_add("highlight",
                                         f"{line_no}.0", f"{line_no}.end")
            self.pseudocode_text.tag_config("highlight",
                                            background="#f39c12", foreground="#1a1a2e")
            self.pseudocode_text.see(f"{line_no}.0")
            self.pseudocode_text.config(state='disabled')
        except Exception:
            pass

    # ── Comparison mode ───────────────────────────────────────────────────────
    def setup_comparison(self):
        algorithms = list(self.algorithm_info.keys())
        selected = simpledialog.askstring(
            "Algorithm Comparison",
            "Enter two algorithm names separated by comma\n"
            f"Available: {', '.join(algorithms)}",
            parent=self.root
        )
        if selected:
            try:
                algo1, algo2 = [a.strip() for a in selected.split(",", 1)]
                if algo1 in algorithms and algo2 in algorithms:
                    self.comparison_mode = True
                    self.comparison_algorithms = [algo1, algo2]
                    self.start_comparison()
                else:
                    messagebox.showerror("Error", "Please enter valid algorithm names")
            except ValueError:
                messagebox.showerror("Error", "Please enter exactly two algorithms separated by comma")


    def start_comparison(self):
        if len(self.comparison_algorithms) != 2:
            return
        a1, a2 = self.comparison_algorithms
        self.log_to_console(f"Comparison: {a1} vs {a2}")
        
        self.sorting = True
        self.paused = False
        self.stop_sorting = False
        self.continue_logging = False # Turn off standard logs for comparison mode to avoid spam
        
        self.data1 = self.original_data.copy()
        self.data2 = self.original_data.copy()
        
        algorithm_map = {
            "Bubble Sort":    bubble_sort,
            "Insertion Sort": insertion_sort,
            "Selection Sort": selection_sort,
            "Merge Sort":     merge_sort,
            "Quick Sort":     quick_sort,
            "Heap Sort":      heap_sort,
            "Shell Sort":     shell_sort,
            "Radix Sort":     radix_sort,
            "Counting Sort":  counting_sort,
            "Bogo Sort":      bogo_sort,
            "Cocktail Shaker Sort": cocktail_shaker_sort,
            "Gnome Sort":     gnome_sort,
            "Tim Sort":       tim_sort
        }
        
        gen1 = algorithm_map[a1](self.data1, BAR_COLOR, BAR_HIGHLIGHT, self.order_var.get())
        gen2 = algorithm_map[a2](self.data2, BAR_COLOR, BAR_HIGHLIGHT, self.order_var.get())
        
        self.log_to_console(f"Left side: {a1} | Right side: {a2}")
        
        speed = max(1, 1000 - self.speed_scale.get())
        self.animate_comparison(gen1, gen2, a1, a2, speed, True, True)

    def animate_comparison(self, gen1, gen2, a1, a2, speed, active1, active2):
        if self.stop_sorting or not self.sorting or self.paused:
            return
            
        try:
            if active1:
                arr1, colors1, _, _, _ = next(gen1)
                self.data1 = arr1.copy()
                self.draw_bars(arr1, colors1, split_index=0, split_total=2)
        except StopIteration:
            if active1: self.log_to_console(f"{a1} finished!", level="success")
            active1 = False
            self.draw_bars(self.data1, [BAR_COLOR]*len(self.data1), split_index=0, split_total=2)
        except BogoSortLimitReached as error:
            active1 = False
            self.log_to_console(f"Left side: {error}", level="error")
            
        try:
            if active2:
                arr2, colors2, _, _, _ = next(gen2)
                self.data2 = arr2.copy()
                self.draw_bars(arr2, colors2, split_index=1, split_total=2)
        except StopIteration:
            if active2: self.log_to_console(f"{a2} finished!", level="success")
            active2 = False
            self.draw_bars(self.data2, [BAR_COLOR]*len(self.data2), split_index=1, split_total=2)
        except BogoSortLimitReached as error:
            active2 = False
            self.log_to_console(f"Right side: {error}", level="error")
            
        if not active1 and not active2:
            self.sorting = False
            self.comparison_mode = False
            self.continue_logging = True
            self.log_to_console("Comparison complete!", level="success")
            return
            
        current_speed = max(1, 1000 - self.speed_scale.get())
        
        if hasattr(self, 'network_app'):
            n = len(self.data) if hasattr(self, 'data') and self.data else 50
            progress = len(self.step_history) / (n * max(1, n//2))
            self.network_app.send_progress(min(0.99, progress))
            
        self.after_id = self.root.after(
            current_speed,
            lambda: self.animate_comparison(gen1, gen2, a1, a2, current_speed, active1, active2)
        )
    # ── Stop / Reset ──────────────────────────────────────────────────────────
    def stop_sorting_func(self):
        if self.sorting or self.paused:
            self.stop_sorting = True
            self.sorting  = False
            self.paused   = False
            self.log_to_console("Sorting stopped")
            if self.after_id:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            if hasattr(self, 'original_data') and self.original_data:
                self.data = self.original_data.copy()
                self.draw_bars(self.data, [BAR_COLOR for _ in range(len(self.data))])

    def update_info_labels(self, time_val, comparisons, swaps, accesses):
        self.time_label.config(text=f"⏱ Time: {time_val:.2f}s")
        self.comparisons_label.config(text=f"🔍 Comparisons: {comparisons}")
        self.swaps_label.config(text=f"🔄 Swaps: {swaps}")
        self.accesses_label.config(text=f"📖 Accesses: {accesses}")


    def update_variable_tracker(self, generator):
        if not hasattr(self, 'var_tree'): return
        self.var_tree.delete(*self.var_tree.get_children())
        if not generator: return
        
        # Some generators (like those from generator expressions) might not have gi_frame easily accessible
        # or we might be stepping through a yield from. 
        # We recursively find the innermost frame if possible.
        frame = getattr(generator, 'gi_frame', None)
        while frame and frame.f_back and frame.f_back.f_code.co_name != 'animate':
            # This is tricky because yield from obscures the inner generator.
            pass # just use the top frame we get
            
        if not frame: return
        
        local_vars = frame.f_locals
        for k, v in local_vars.items():
            if isinstance(v, (int, float, str, bool)) and k not in ('comparisons', 'swaps', 'accesses', 'order', 'bar_color', 'bar_highlight', 'log_callback', 'self'):
                self.var_tree.insert("", "end", values=(k, str(v)))

    def scrub_timeline(self, val):
        if self.sorting or self.replaying: return
        idx = int(float(val))
        if hasattr(self, 'replay_manager') and idx < len(self.replay_manager.frames):
            arr, colors = self.replay_manager.frames[idx]
            self.data = arr.copy()
            self.draw_bars(arr, colors)

    def run_custom_sort(self):
        code = self.custom_text.get("1.0", "end")
        from custom_runner import get_custom_sort
        success, result = get_custom_sort(code)
        if not success:
            self.log_to_console(result, level="error")
            import tkinter.messagebox as mb
            mb.showerror("Custom Code Error", result)
            return
            
        self.log_to_console("Custom Sort Compiled Successfully!", level="success")
        self.selected_algo.set("Custom Sort")
        self.algorithm_info["Custom Sort"] = {
            "description": "User-defined custom algorithm.",
            "pseudocode": "See Custom Code tab.",
            "complexity": "Time: ?\nSpace: ?"
        }
        self.update_algorithm_info()
        self.custom_sort_func = result
        self.start_sorting()

    def reset(self):
        self.stop_sorting_func()
        self.replaying = False
        self.generate_array("random")
        self.log_to_console("Application reset")

    def toggle_sound(self):
        enabled = self.sound_manager.toggle()
        self.log_to_console("Sound " + ("Enabled" if enabled else "Disabled"))
        return enabled

    def export_csv(self):
        import tkinter.filedialog as fd
        path = fd.asksaveasfilename(defaultextension=".csv",
                                    filetypes=[("CSV files", "*.csv")])
        if path:
            if self.stats_exporter.export_csv(path):
                self.log_to_console(f"Exported stats to {path}")
            else:
                self.log_to_console("No stats to export yet")

    def toggle_replay(self):
        if not self.replay_manager.has_frames or self.sorting:
            self.log_to_console("Nothing to replay or currently sorting")
            return
        if self.replaying:
            self.replaying = False
            self.log_to_console("Stopped replay")
            return
            
        self.replaying = True
        self.log_to_console("Replaying last sort...")
        self._replay_step(0)

    def _replay_step(self, frame_idx):
        if not self.replaying or frame_idx >= len(self.replay_manager):
            self.replaying = False
            if frame_idx >= len(self.replay_manager):
                self.log_to_console("Replay finished")
            return
        arr, colors = self.replay_manager.frames[frame_idx]
        self.data = arr
        self.draw_bars(arr, colors)
        
        current_speed = max(1, 1000 - self.speed_scale.get())
        self.root.after(current_speed, lambda: self._replay_step(frame_idx + 1))
        
    def start_tournament(self):
        if self.sorting:
            self.log_to_console("Stop sorting to run tournament")
            return
        self.log_to_console(f"Running tournament on {len(self.data)} elements...")
        def progress(done, total, name):
            self.log_to_console(f"Tournament: running {name}...")
            self.root.update()
        results = run_tournament(self.data, self.order_var.get(), progress)
        self.log_to_console("Tournament finished!")
        
        for r in results:
            if r['error']:
                self.log_to_console(f"#{r['rank']} {r['algorithm']}: ERROR")
            else:
                self.log_to_console(f"#{r['rank']} {r['algorithm']}: {r['time_ms']}ms, {r['comparisons']} comparisons")

    def get_logger(self):
        def logger(message):
            if self.continue_logging:
                self.log_to_console(message)
        return logger

    def hsv_to_hex(self, h, s=1.0, v=1.0):
        """Convert HSV to hex colour (h: 0-360)."""
        r, g, b = colorsys.hsv_to_rgb(h / 360, s, v)
        return "#{:02x}{:02x}{:02x}".format(int(r*255), int(g*255), int(b*255))
    def open_pathfinding(self):
        top = __import__('tkinter').Toplevel(self.root)
        top.title('Pathfinding 2D')
        top.geometry('800x600')
        from pathfinding_ui import PathfindingUI
        PathfindingUI(top)

    def open_ai_trainer(self):
        import ai_trainer
        top = tk.Toplevel(self.root)
        top.title("AI Trainer")
        top.geometry("800x600")
        app = ai_trainer.AITrainerUI(top, self)

    def open_big_o_grapher(self):
        import big_o_grapher
        top = tk.Toplevel(self.root)
        top.title("Empirical Big-O Grapher")
        top.geometry("800x600")
        top.config(bg="#2d3436")
        app = big_o_grapher.BigOGrapher(top, self.algorithm_info)
        
        def on_close():
            app.running = False
            top.destroy()
        top.protocol("WM_DELETE_WINDOW", on_close)
