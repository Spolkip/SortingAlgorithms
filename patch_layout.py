import re

with open("ui_setup.py", "r", encoding="utf-8") as f:
    ui = f.read()

new_controls = """    # ── Control area (organized into 4 rows) ──────────────────────────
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
    styled_combo(viz_frame, textvariable=v.viz_mode, values=["Bars", "Dots", "Lines", "Color Gradient", "Rainbow Bars", "Circular", "Image Pixels"], width=12).pack(side=tk.LEFT, padx=(2, 0))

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
"""

start_idx = ui.find("    # ── Control area (two rows, wraps gracefully) ──────────────────────────")
end_idx = ui.find("    # ── Info bar ───────────────────────────────────────────────────────────")

if start_idx != -1 and end_idx != -1:
    ui = ui[:start_idx] + new_controls + "\n" + ui[end_idx:]
    with open("ui_setup.py", "w", encoding="utf-8") as f:
        f.write(ui)
    print("Success")
else:
    print("Failed to find indices")
