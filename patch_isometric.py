import re

with open("visualizer.py", "r", encoding="utf-8") as f:
    text = f.read()

iso_code = """        elif mode == "Circular":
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
                    )"""

# Use regex to replace the circular block completely with the circular + isometric block.
# We find exactly the `elif mode == "Circular":` block up to `self.draw_complexity_graph()`
pattern = r'        elif mode == "Circular":.*?self\.draw_complexity_graph\(\)'
replacement = iso_code + "\n\n        # Draw complexity graph\n        self.draw_complexity_graph()"
text = re.sub(pattern, replacement, text, flags=re.DOTALL)

with open("visualizer.py", "w", encoding="utf-8") as f:
    f.write(text)
