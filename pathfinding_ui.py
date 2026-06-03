import tkinter as tk
import time
from collections import deque
import heapq

class PathfindingUI:
    def __init__(self, parent_frame):
        self.frame = tk.Frame(parent_frame, bg="#2d3436")
        self.frame.pack(fill=tk.BOTH, expand=True)
        
        self.rows = 20
        self.cols = 20
        self.start_node = (2, 2)
        self.end_node = (17, 17)
        self.walls = set()
        
        ctrl = tk.Frame(self.frame, bg="#2d3436")
        ctrl.pack(fill=tk.X, pady=5)
        
        tk.Button(ctrl, text="Run A*", command=self.run_astar, bg="#00b894", fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=5)
        tk.Button(ctrl, text="Run Dijkstra", command=self.run_dijkstra, bg="#0984e3", fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=5)
        tk.Button(ctrl, text="Gen Maze", command=self.generate_maze, bg="#8e44ad", fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=5)
        tk.Button(ctrl, text="Clear Walls", command=self.clear_walls, bg="#d63031", fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=5)
        tk.Button(ctrl, text="Clear Path", command=self.draw_grid, bg="#f39c12", fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=5)
        
        self.canvas = tk.Canvas(self.frame, bg="white", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas.bind("<B1-Motion>", self.add_wall)
        self.canvas.bind("<Button-1>", self.add_wall)
        self.canvas.bind("<B3-Motion>", self.remove_wall)
        self.canvas.bind("<Button-3>", self.remove_wall)
        self.canvas.bind("<Configure>", lambda e: self.draw_grid())

    def add_wall(self, event):
        w = self.canvas.winfo_width() / self.cols
        h = self.canvas.winfo_height() / self.rows
        col, row = int(event.x // w), int(event.y // h)
        if (row, col) != self.start_node and (row, col) != self.end_node:
            self.walls.add((row, col))
            self.draw_node(row, col, "#2d3436")

    def remove_wall(self, event):
        w = self.canvas.winfo_width() / self.cols
        h = self.canvas.winfo_height() / self.rows
        col, row = int(event.x // w), int(event.y // h)
        if (row, col) in self.walls:
            self.walls.remove((row, col))
            self.draw_node(row, col, "white")

    def draw_grid(self):
        self.canvas.delete("all")
        w = max(1, self.canvas.winfo_width() / self.cols)
        h = max(1, self.canvas.winfo_height() / self.rows)
        for r in range(self.rows):
            for c in range(self.cols):
                color = "white"
                if (r, c) == self.start_node: color = "#00b894"
                elif (r, c) == self.end_node: color = "#d63031"
                elif (r, c) in self.walls: color = "#2d3436"
                self.canvas.create_rectangle(c*w, r*h, (c+1)*w, (r+1)*h, fill=color, outline="#b2bec3")

    def draw_node(self, r, c, color):
        if (r, c) == self.start_node or (r, c) == self.end_node: return
        w = self.canvas.winfo_width() / self.cols
        h = self.canvas.winfo_height() / self.rows
        self.canvas.create_rectangle(c*w, r*h, (c+1)*w, (r+1)*h, fill=color, outline="#b2bec3")

    def get_neighbors(self, r, c):
        for dr, dc in [(0,1), (1,0), (0,-1), (-1,0)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols and (nr, nc) not in self.walls:
                yield nr, nc

    def run_dijkstra(self):
        self.draw_grid()
        queue = deque([self.start_node])
        visited = {self.start_node: None}
        while queue:
            curr = queue.popleft()
            if curr == self.end_node:
                self.reconstruct_path(visited)
                return
            for nxt in self.get_neighbors(*curr):
                if nxt not in visited:
                    visited[nxt] = curr
                    queue.append(nxt)
                    self.draw_node(nxt[0], nxt[1], "#74b9ff")
                    self.canvas.update()
                    time.sleep(0.005)

    def run_astar(self):
        self.draw_grid()
        count = 0
        pq = [(0, count, self.start_node)]
        visited = {self.start_node: None}
        g_score = {self.start_node: 0}
        def h(p1, p2): return abs(p1[0]-p2[0]) + abs(p1[1]-p2[1])
        while pq:
            _, _, curr = heapq.heappop(pq)
            if curr == self.end_node:
                self.reconstruct_path(visited)
                return
            for nxt in self.get_neighbors(*curr):
                t_g_score = g_score[curr] + 1
                if nxt not in g_score or t_g_score < g_score[nxt]:
                    g_score[nxt] = t_g_score
                    f_score = t_g_score + h(nxt, self.end_node)
                    count += 1
                    heapq.heappush(pq, (f_score, count, nxt))
                    visited[nxt] = curr
                    self.draw_node(nxt[0], nxt[1], "#74b9ff")
                    self.canvas.update()
                    time.sleep(0.005)

    def reconstruct_path(self, visited):
        curr = visited[self.end_node]
        while curr != self.start_node:
            self.draw_node(curr[0], curr[1], "#f1c40f")
            curr = visited[curr]
            self.canvas.update()
            time.sleep(0.01)

    def clear_walls(self):
        self.walls.clear()
        self.draw_grid()

    def generate_maze(self):
        import random
        self.walls.clear()
        for r in range(self.rows):
            for c in range(self.cols):
                self.walls.add((r, c))
                
        self.draw_grid()
        
        stack = [(0, 0)]
        self.walls.remove((0, 0))
        if self.start_node in self.walls: self.walls.remove(self.start_node)
        if self.end_node in self.walls: self.walls.remove(self.end_node)
        
        visited = {(0, 0)}
        
        while stack:
            r, c = stack[-1]
            neighbors = []
            for dr, dc in [(0, 2), (2, 0), (0, -2), (-2, 0)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols and (nr, nc) not in visited:
                    neighbors.append((nr, nc, r + dr//2, c + dc//2))
                    
            if neighbors:
                nr, nc, wr, wc = random.choice(neighbors)
                if (nr, nc) in self.walls: self.walls.remove((nr, nc))
                if (wr, wc) in self.walls: self.walls.remove((wr, wc))
                
                self.draw_node(nr, nc, "white")
                self.draw_node(wr, wc, "white")
                self.canvas.update()
                time.sleep(0.01)
                
                visited.add((nr, nc))
                stack.append((nr, nc))
            else:
                stack.pop()
