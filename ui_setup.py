import tkinter as tk
from tkinter import ttk, scrolledtext
from constants import *


def apply_ttk_dark_style():
    """Configure ttk widgets for the dark theme so text is always readable."""
    style = ttk.Style()
    try:
        style.theme_use('clam')  # 'clam' supports the most colour overrides
    except Exception:
        pass

    # Combobox: dark field, white text
    style.configure(
        "Dark.TCombobox",
        fieldbackground="#3d4a52",
        background="#3d4a52",
        foreground="white",
        selectbackground="#00b894",
        selectforeground="white",
        arrowcolor="white",
        borderwidth=0,
        relief="flat",
    )
    style.map(
        "Dark.TCombobox",
        fieldbackground=[("readonly", "#3d4a52"), ("disabled", "#2d3436")],
        foreground=[("readonly", "white"), ("disabled", "#636e72")],
        selectbackground=[("readonly", "#00b894")],
        selectforeground=[("readonly", "white")],
    )
    # Notebook tabs
    style.configure(
        "Dark.TNotebook",
        background=CONSOLE_BG,
        borderwidth=0,
        tabmargins=[0, 0, 0, 0],
    )
    style.configure(
        "Dark.TNotebook.Tab",
        background="#2d3436",
        foreground="#b2bec3",
        padding=[10, 5],
        font=("Segoe UI", 9),
        borderwidth=0,
    )
    style.map(
        "Dark.TNotebook.Tab",
        background=[("selected", BUTTON_COLOR)],
        foreground=[("selected", "white")],
    )
    
    style.configure(
        "Dark.Treeview",
        background=CONSOLE_BG,
        foreground="white",
        fieldbackground=CONSOLE_BG,
        borderwidth=0
    )
    style.configure("Dark.Treeview.Heading", background="#3d4a52", foreground="white", relief="flat")
    style.map("Dark.Treeview.Heading", background=[('active', BUTTON_COLOR)])


def styled_combo(parent, textvariable, values, width=12, **kwargs):
    """Create a dark-themed Combobox with visible text."""
    cb = ttk.Combobox(
        parent,
        textvariable=textvariable,
        values=values,
        width=width,
        state="readonly",
        style="Dark.TCombobox",
        **kwargs
    )
    # Force the dropdown listbox colours via option_add
    cb.option_add('*TCombobox*Listbox.background', '#3d4a52')
    cb.option_add('*TCombobox*Listbox.foreground', 'white')
    cb.option_add('*TCombobox*Listbox.selectBackground', BUTTON_COLOR)
    cb.option_add('*TCombobox*Listbox.selectForeground', 'white')
    return cb


# ── Button helper ──────────────────────────────────────────────────────────────
def make_button(parent, text, command, color=BUTTON_COLOR,
                hover_color=BUTTON_ACTIVE, **kwargs):
    """Create a styled button with hover feedback."""
    btn = tk.Button(
        parent, text=text, command=command,
        bg=color, fg="white",
        activebackground=hover_color, activeforeground="white",
        relief=tk.FLAT, bd=0,
        padx=7, pady=4,
        cursor="hand2",
        font=("Segoe UI", 9, "bold"),
        **kwargs
    )
    btn.bind("<Enter>", lambda e, b=btn, c=hover_color: b.config(bg=c))
    btn.bind("<Leave>", lambda e, b=btn, c=color: b.config(bg=c))
    return btn


def add_resize_handle(parent):
    """Adds a vertical drag-to-resize handle at the bottom of a container."""
    handle = tk.Frame(parent, bg=CONSOLE_DRAG_HANDLE_COLOR,
                      height=RESIZE_HANDLE_HEIGHT, cursor="sb_v_double_arrow")
    handle.pack(side=tk.BOTTOM, fill=tk.X)

    def start_resize(event):
        handle._sh = parent.winfo_height()
        handle._sy = event.y_root

    def do_resize(event):
        if hasattr(handle, '_sh'):
            delta = event.y_root - handle._sy
            parent.config(height=max(80, handle._sh + delta))

    def stop_resize(event):
        handle.__dict__.pop('_sh', None)
        handle.__dict__.pop('_sy', None)

    handle.bind("<ButtonPress-1>", start_resize)
    handle.bind("<B1-Motion>", do_resize)
    handle.bind("<ButtonRelease-1>", stop_resize)


def setup_ui(visualizer):
    v = visualizer  # shorthand

    # ── Root grid weights so everything scales ─────────────────────────────
    v.root.columnconfigure(0, weight=1)
    v.root.rowconfigure(0, weight=1)

    # Apply dark ttk styling globally
    apply_ttk_dark_style()

    # ── Menu Bar ─────────────────────────────────────────────────────────────
    menubar = tk.Menu(v.root)
    tools_menu = tk.Menu(menubar, tearoff=0)
    tools_menu.add_command(label="Pathfinding 2D", command=v.open_pathfinding)
    tools_menu.add_command(label="AI Trainer", command=v.open_ai_trainer)
    tools_menu.add_command(label="Empirical Big-O Grapher", command=v.open_big_o_grapher)
    menubar.add_cascade(label="Tools", menu=tools_menu)
    v.root.config(menu=menubar)

    # ── Main Layout (PanedWindow) ─────────────────────────────────────────────
    v.main_paned = tk.PanedWindow(
        v.root, orient=tk.HORIZONTAL,
        bg=BG_COLOR, sashrelief=tk.FLAT,
        sashwidth=PANED_SASH_WIDTH, opaqueresize=True
    )
    v.main_paned.pack(fill=tk.BOTH, expand=True)

    # Left panel
    v.left_frame = tk.Frame(v.main_paned, bg=BG_COLOR)
    v.main_paned.add(v.left_frame, minsize=600, stretch='always')

    # Right panel
    v.right_frame = tk.Frame(v.main_paned, bg=CONSOLE_BG, width=350)
    v.main_paned.add(v.right_frame, minsize=250)

    # ── Drag handle on right panel ─────────────────────────────────────────
    v.drag_handle = tk.Frame(v.right_frame, bg=CONSOLE_DRAG_HANDLE_COLOR,
                              height=20, cursor="fleur")
    v.drag_handle.pack(fill=tk.X)

    drag_data = {}  # Use a dict in closure (avoids hasattr on widget)

    def start_drag(event):
        drag_data['x'] = event.x_root
        drag_data['y'] = event.y_root
        drag_data['active'] = True

    def stop_drag(event):
        drag_data['active'] = False

    def do_drag(event):
        if drag_data.get('active'):
            dx = event.x_root - drag_data['x']
            dy = event.y_root - drag_data['y']
            # Move sash rather than place() to keep PanedWindow integrity
            try:
                sash_x = v.main_paned.sash_coord(0)[0] + dx
                v.main_paned.sash_place(0, sash_x, 1)
            except Exception:
                pass
            drag_data['x'] = event.x_root
            drag_data['y'] = event.y_root

    v.drag_handle.bind("<ButtonPress-1>", start_drag)
    v.drag_handle.bind("<ButtonRelease-1>", stop_drag)
    v.drag_handle.bind("<B1-Motion>", do_drag)

    # ── Control area (organized into 4 rows) ──────────────────────────
    control_outer = tk.Frame(v.left_frame, bg=CONTROL_BG)
    control_outer.pack(fill=tk.X)

    def lbl(parent, text):
        return tk.Label(parent, text=text, bg=CONTROL_BG, fg="white", font=("Segoe UI", 9))

    # ROW 1 — Configuration
    row1 = tk.Frame(control_outer, bg=CONTROL_BG, padx=6, pady=4)
    row1.pack(fill=tk.X)

    # Algorithm selector
    algo_frame = tk.Frame(row1, bg=CONTROL_BG)
    algo_frame.pack(side=tk.LEFT, padx=(0, 6))
    lbl(algo_frame, "Algorithm:").pack(side=tk.LEFT)
    algo_menu = styled_combo(algo_frame, textvariable=v.selected_algo, values=list(v.algorithm_info.keys()), width=14)
    algo_menu.current(0)
    algo_menu.pack(side=tk.LEFT, padx=(2, 0))
    algo_menu.bind("<<ComboboxSelected>>", lambda e: v.update_algorithm_info())
    make_button(algo_frame, "ℹ", v.show_algorithm_info, color="#6c5ce7", hover_color="#a29bfe").pack(side=tk.LEFT, padx=2)
    make_button(algo_frame, "🌐 Wiki", v.open_wiki, color="#00cec9", hover_color="#81ecec").pack(side=tk.LEFT, padx=(0, 2))

    # Order
    ord_frame = tk.Frame(row1, bg=CONTROL_BG)
    ord_frame.pack(side=tk.LEFT, padx=(0, 6))
    lbl(ord_frame, "Order:").pack(side=tk.LEFT)
    styled_combo(ord_frame, textvariable=v.order_var, values=["Ascending", "Descending"], width=10).pack(side=tk.LEFT, padx=(2, 0))

    # Display mode
    viz_frame = tk.Frame(row1, bg=CONTROL_BG)
    viz_frame.pack(side=tk.LEFT, padx=(0, 6))
    lbl(viz_frame, "Display:").pack(side=tk.LEFT)
    styled_combo(viz_frame, textvariable=v.viz_mode, values=["Bars", "Dots", "Lines", "Color Gradient", "Rainbow Bars", "Circular", "Image Pixels", "Isometric 3D"], width=12).pack(side=tk.LEFT, padx=(2, 0))

    make_button(row1, "🖼️ Load Image", v.load_image_prompt, color="#74b9ff", hover_color="#0984e3").pack(side=tk.LEFT, padx=5)

    # ROW 2 — Array & Sliders
    row2 = tk.Frame(control_outer, bg=CONTROL_BG, padx=6, pady=4)
    row2.pack(fill=tk.X)

    arr_frame = tk.Frame(row2, bg=CONTROL_BG)
    arr_frame.pack(side=tk.LEFT, padx=(0, 6))
    lbl(arr_frame, "Pattern:").pack(side=tk.LEFT)
    array_menu = styled_combo(arr_frame, textvariable=None, values=["Random", "Sorted", "Reversed", "Nearly Sorted", "Few Unique", "Custom"], width=11)
    array_menu.current(0)
    array_menu.pack(side=tk.LEFT, padx=(2, 0))
    array_menu.bind("<<ComboboxSelected>>", lambda e: v.handle_array_generation(array_menu.get()))
    make_button(arr_frame, "⟳ Gen", lambda: v.handle_array_generation(array_menu.get())).pack(side=tk.LEFT, padx=2)

    spd_frame = tk.Frame(row2, bg=CONTROL_BG)
    spd_frame.pack(side=tk.LEFT, padx=(10, 6))
    lbl(spd_frame, "Speed:").pack(side=tk.LEFT)
    tk.Scale(spd_frame, from_=1, to=1000, orient=tk.HORIZONTAL, variable=v.speed_scale, bg=CONTROL_BG, fg="white", highlightthickness=0, troughcolor="#4a5568", activebackground=BUTTON_COLOR, length=110, showvalue=True, font=("Segoe UI", 7)).pack(side=tk.LEFT)

    sz_frame = tk.Frame(row2, bg=CONTROL_BG)
    sz_frame.pack(side=tk.LEFT, padx=(10, 6))
    lbl(sz_frame, "Size:").pack(side=tk.LEFT)
    tk.Scale(sz_frame, from_=2, to=200, orient=tk.HORIZONTAL, variable=v.data_size, bg=CONTROL_BG, fg="white", highlightthickness=0, troughcolor="#4a5568", activebackground=BUTTON_COLOR, length=90, showvalue=True, font=("Segoe UI", 7)).pack(side=tk.LEFT)

    # ROW 3 — Primary Actions
    row3 = tk.Frame(control_outer, bg=CONTROL_BG, padx=6, pady=3)
    row3.pack(fill=tk.X)

    primary_btns = [
        ("▶ Start",   v.start_sorting,    "#00b894", "#55efc4"),
        ("⏸ Pause",   v.toggle_pause,     "#0984e3", "#74b9ff"),
        ("⏹ Stop",    v.stop_sorting_func,"#d63031", "#ff7675"),
        ("⟳ Reset",   v.reset,            "#636e72", "#b2bec3"),
        ("⏩ Step",    v.step_forward,     "#6c5ce7", "#a29bfe"),
        ("⏪ Back",    v.step_backward,    "#6c5ce7", "#a29bfe"),
    ]
    for text, cmd, col, hover in primary_btns:
        make_button(row3, text, cmd, color=col, hover_color=hover).pack(side=tk.LEFT, padx=3, pady=1)

    tk.Checkbutton(row3, text="Step Mode", variable=v.step_mode, bg=CONTROL_BG, fg="white", selectcolor="#2d3436", activebackground=CONTROL_BG, activeforeground="white", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=10)

    # ROW 4 — Secondary Actions & Features
    row4 = tk.Frame(control_outer, bg=CONTROL_BG, padx=6, pady=3)
    row4.pack(fill=tk.X)

    secondary_btns = [
        ("⚖ Compare", v.setup_comparison, "#e17055", "#fab1a0"),
        ("🏆 Tourney", v.start_tournament, "#f39c12", "#f1c40f"),
        ("⏯ Replay",  v.toggle_replay,    "#8e44ad", "#9b59b6"),
        ("🔊 Sound",   v.toggle_sound,     "#16a085", "#1abc9c"),
        ("📊 Export",  v.export_csv,       "#34495e", "#2c3e50"),
        ("🎨 Theme",   v.toggle_theme,     "#fd79a8", "#fdcfe8"),
    ]
    for text, cmd, col, hover in secondary_btns:
        make_button(row4, text, cmd, color=col, hover_color=hover).pack(side=tk.LEFT, padx=3, pady=1)

    tk.Checkbutton(row4, text="Show Values", variable=v.show_positions, bg=CONTROL_BG, fg="white", selectcolor="#2d3436", activebackground=CONTROL_BG, activeforeground="white", command=v.redraw, font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=10)

    # ── Info bar ───────────────────────────────────────────────────────────
    info_frame = tk.Frame(v.left_frame, bg=BG_COLOR, padx=10, pady=4)
    info_frame.pack(fill=tk.X)

    def info_lbl(text, accent=False):
        color = "#00b894" if accent else "#dfe6e9"
        l = tk.Label(info_frame, text=text, bg=BG_COLOR, fg=color,
                     font=("Segoe UI", 9, "bold" if accent else "normal"))
        l.pack(side=tk.LEFT, padx=10)
        return l

    v.time_label        = info_lbl("⏱ Time: 0.00s")
    v.comparisons_label = info_lbl("🔍 Comparisons: 0")
    v.swaps_label       = info_lbl("🔄 Swaps: 0")
    v.accesses_label    = info_lbl("📖 Accesses: 0")
    v.complexity_label  = info_lbl("O(n): ", accent=True)

    # ── Main canvas ────────────────────────────────────────────────────────
    v.canvas = tk.Canvas(v.left_frame, bg=BG_COLOR,
                         highlightthickness=0)
    v.canvas.pack(fill=tk.BOTH, expand=True, padx=8, pady=(4, 0))
    
    # ── Timeline Scrubber ──────────────────────────────────────────────────
    scrubber_frame = tk.Frame(v.left_frame, bg=BG_COLOR)
    scrubber_frame.pack(fill=tk.X, padx=8, pady=(0, 4))
    
    tk.Label(scrubber_frame, text="⏪ Timeline:", bg=BG_COLOR, fg="#b2bec3", font=("Segoe UI", 9)).pack(side=tk.LEFT)
    v.timeline_scale = tk.Scale(scrubber_frame, from_=0, to=0, orient=tk.HORIZONTAL, 
                                bg=BG_COLOR, fg="white", highlightthickness=0, 
                                troughcolor="#2d3436", showvalue=False, command=v.scrub_timeline)
    v.timeline_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

    # ── Complexity graph ───────────────────────────────────────────────────
    v.complexity_canvas = tk.Canvas(v.left_frame, bg=BG_COLOR,
                                    height=90, highlightthickness=0)
    v.complexity_canvas.pack(fill=tk.X, padx=8, pady=(2, 8))

    # ── Right panel: tabbed notebook ───────────────────────────────────────
    v.notebook = ttk.Notebook(v.right_frame, style="Dark.TNotebook")
    v.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 0))

    tab_font = ("Consolas", 10)

    # Pseudocode tab
    pseudo_frame = tk.Frame(v.notebook, bg=CONSOLE_BG)
    v.notebook.add(pseudo_frame, text="  Pseudocode  ")
    v.pseudocode_text = scrolledtext.ScrolledText(
        pseudo_frame, bg=CONSOLE_BG, fg=CONSOLE_TEXT,
        wrap=tk.WORD, state='disabled', font=tab_font,
        relief=tk.FLAT, bd=0, insertbackground="white"
    )
    v.pseudocode_text.pack(fill=tk.BOTH, expand=True)
    add_resize_handle(pseudo_frame)

    # Console tab
    console_frame = tk.Frame(v.notebook, bg=CONSOLE_BG)
    v.notebook.add(console_frame, text="  Console  ")
    v.console = scrolledtext.ScrolledText(
        console_frame, bg=CONSOLE_BG, fg=CONSOLE_TEXT,
        wrap=tk.WORD, state='disabled', font=tab_font,
        relief=tk.FLAT, bd=0, insertbackground="white"
    )
    v.console.pack(fill=tk.BOTH, expand=True)
    add_resize_handle(console_frame)

    # Complexity tab
    complexity_frame = tk.Frame(v.notebook, bg=CONSOLE_BG)
    v.notebook.add(complexity_frame, text="  Complexity  ")
    v.complexity_text = tk.Text(
        complexity_frame, bg=CONSOLE_BG, fg=CONSOLE_TEXT,
        wrap=tk.WORD, state='disabled', font=tab_font,
        relief=tk.FLAT, bd=0, insertbackground="white"
    )
    v.complexity_text.pack(fill=tk.BOTH, expand=True)
    add_resize_handle(complexity_frame)
    
    # Variables tab
    var_frame = tk.Frame(v.notebook, bg=CONSOLE_BG)
    v.notebook.add(var_frame, text="  Variables  ")
    v.var_tree = ttk.Treeview(var_frame, columns=("Name", "Value"), show="headings", style="Dark.Treeview")
    v.var_tree.heading("Name", text="Variable")
    v.var_tree.heading("Value", text="Value")
    v.var_tree.pack(fill=tk.BOTH, expand=True)
    add_resize_handle(var_frame)
    
    # Custom Code tab
    custom_frame = tk.Frame(v.notebook, bg=CONSOLE_BG)
    v.notebook.add(custom_frame, text="  Custom Code  ")
    from custom_runner import DEFAULT_CUSTOM_CODE
    v.custom_text = scrolledtext.ScrolledText(
        custom_frame, bg=CONSOLE_BG, fg=CONSOLE_TEXT,
        wrap=tk.WORD, font=tab_font,
        relief=tk.FLAT, bd=0, insertbackground="white"
    )
    v.custom_text.insert(tk.END, DEFAULT_CUSTOM_CODE)
    v.custom_text.pack(fill=tk.BOTH, expand=True)
    
    run_custom_btn = tk.Button(custom_frame, text="▶ Run Custom Sort", command=v.run_custom_sort, bg="#00b894", fg="white", relief=tk.FLAT, font=("Segoe UI", 9, "bold"))
    run_custom_btn.pack(fill=tk.X, pady=2)
    add_resize_handle(custom_frame)

    # Populate initial algorithm info
    v.update_algorithm_info()