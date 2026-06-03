import tkinter as tk
import random
import time
import threading

class AITrainerUI:
    def __init__(self, parent_frame, visualizer):
        self.v = visualizer
        self.frame = tk.Frame(parent_frame, bg="#2d3436")
        self.frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(self.frame, text="Sorting AI Trainer (Evolutionary)", bg="#2d3436", fg="white", font=("Segoe UI", 12, "bold")).pack(pady=5)
        
        row1 = tk.Frame(self.frame, bg="#2d3436")
        row1.pack(fill=tk.X, pady=5)
        
        tk.Button(row1, text="Start Evolution", command=self.start_evolution, bg="#00b894", fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=5)
        tk.Button(row1, text="Stop", command=self.stop_evolution, bg="#d63031", fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=5)
        
        self.gen_lbl = tk.Label(self.frame, text="Generation: 0 | Best Fitness: 0", bg="#2d3436", fg="#fdcb6e")
        self.gen_lbl.pack(pady=5)
        
        self.canvas = tk.Canvas(self.frame, height=200, bg="#1e1e1e", highlightthickness=0)
        self.canvas.pack(fill=tk.X, pady=5)
        
        self.running = False
        self.history = []
        
        self.frame.bind("<Destroy>", self.on_destroy)
        
    def on_destroy(self, event):
        self.running = False
        
    def start_evolution(self):
        if self.running: return
        self.running = True
        self.history = []
        threading.Thread(target=self.evolve, daemon=True).start()
        
    def stop_evolution(self):
        self.running = False

    def fitness(self, genome, arr):
        # Apply swaps
        temp = arr.copy()
        n = len(temp)
        for idx1, idx2 in genome:
            if 0 <= idx1 < n and 0 <= idx2 < n:
                if temp[idx1] > temp[idx2]:
                    temp[idx1], temp[idx2] = temp[idx2], temp[idx1]
        
        # Count inversions
        inv = 0
        for i in range(n):
            for j in range(i+1, n):
                if temp[i] > temp[j]:
                    inv += 1
        return -inv # higher is better (0 is sorted)

    def evolve(self):
        pop_size = 50
        genome_length = 100
        n = len(self.v.original_data) if hasattr(self.v, 'original_data') and self.v.original_data else 50
        
        population = [[(random.randint(0, n-1), random.randint(0, n-1)) for _ in range(genome_length)] for _ in range(pop_size)]
        
        target_arr = list(range(n))
        random.shuffle(target_arr)
        
        gen = 0
        while self.running and gen < 500:
            gen += 1
            scored = [(self.fitness(g, target_arr), g) for g in population]
            scored.sort(key=lambda x: x[0], reverse=True)
            
            best_score = scored[0][0]
            self.history.append(best_score)
            self.v.root.after(0, self.update_ui, gen, best_score)
            
            if best_score == 0:
                self.running = False
                break
                
            # Selection and Crossover
            next_pop = []
            for i in range(pop_size // 2):
                p1 = scored[random.randint(0, 10)][1]
                p2 = scored[random.randint(0, 10)][1]
                split = random.randint(0, genome_length)
                c1 = p1[:split] + p2[split:]
                c2 = p2[:split] + p1[split:]
                
                # Mutation
                for child in (c1, c2):
                    for m in range(2): # mutate 2 genes
                        idx = random.randint(0, genome_length-1)
                        child[idx] = (random.randint(0, n-1), random.randint(0, n-1))
                next_pop.extend([c1, c2])
                
            population = next_pop
            time.sleep(0.05)

    def update_ui(self, gen, score):
        try:
            self.gen_lbl.config(text=f"Generation: {gen} | Best Fitness: {score} (0 is perfect)")
            self.canvas.delete("all")
            w = self.canvas.winfo_width()
            h = self.canvas.winfo_height()
            
            if len(self.history) < 2: return
            
            max_h = abs(min(self.history)) if min(self.history) != 0 else 1
            dx = w / len(self.history)
            
            points = []
            for i, val in enumerate(self.history):
                x = i * dx
                y = h - ((val + max_h) / max_h) * (h - 20)
                points.extend([x, y])
                
            self.canvas.create_line(points, fill="#00b894", width=2)
        except Exception:
            self.running = False
