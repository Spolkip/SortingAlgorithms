import re

# --- Patch ui_setup.py ---
with open("ui_setup.py", "r", encoding="utf-8") as f:
    ui = f.read()

# Add "Image Pixels" to modes
ui = ui.replace('values=["Bars", "Dots", "Lines", "Color Gradient", "Rainbow Bars", "Circular"]',
                'values=["Bars", "Dots", "Lines", "Color Gradient", "Rainbow Bars", "Circular", "Image Pixels"]')

# Add "Load Image" button next to Viz Mode
load_img_btn = """
    v.viz_mode = tk.StringVar(value="Bars")
    v.viz_mode_combo = styled_combo(row1, v.viz_mode, 
                                    values=["Bars", "Dots", "Lines", "Color Gradient", "Rainbow Bars", "Circular", "Image Pixels"],
                                    width=14)
    v.viz_mode_combo.pack(side=tk.LEFT, padx=5)
    
    v.load_img_btn = tk.Button(row1, text="🖼️ Load Image", command=v.load_image_prompt, bg="#74b9ff", fg="white", font=btn_font, relief=tk.FLAT)
    v.load_img_btn.pack(side=tk.LEFT, padx=5)
"""
ui = re.sub(r'    v.viz_mode = tk.StringVar.*?v.viz_mode_combo.pack\(side=tk.LEFT, padx=5\)', load_img_btn, ui, flags=re.DOTALL)

with open("ui_setup.py", "w", encoding="utf-8") as f:
    f.write(ui)


# --- Patch visualizer.py ---
with open("visualizer.py", "r", encoding="utf-8") as f:
    viz = f.read()

# 1. Add load_image_prompt method
load_img_method = """    def load_image_prompt(self):
        from tkinter import filedialog
        import image_processor
        filepath = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")])
        if not filepath: return
        
        self.log_to_console(f"Loading image... {filepath}")
        pixels, size = image_processor.load_image(filepath, size=64) # 64x64 = 4096 pixels
        if pixels is None:
            self.log_to_console(f"Failed to load image: {size}", level="error")
            return
            
        self.viz_mode.set("Image Pixels")
        self.image_size = size
        self.data = image_processor.scramble_pixels(pixels)
        self.original_data = self.data.copy()
        self.draw_bars(self.data, ["#ffffff"]*len(self.data))
        self.log_to_console(f"Image loaded and scrambled (64x64 pixels).")

    def generate_data(self):"""
viz = viz.replace("    def generate_data(self):", load_img_method)

# 2. Modify draw_bars to render Image Pixels
draw_bars_image_mode = """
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
"""
viz = viz.replace('        elif mode == "Circular":', draw_bars_image_mode + '\n        elif mode == "Circular":')

with open("visualizer.py", "w", encoding="utf-8") as f:
    f.write(viz)

print("Phase 2 complete!")
