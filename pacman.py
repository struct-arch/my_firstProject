
Pacman - a simple Pacman game in Python using tkinter (no install needed).

Controls:
    Arrow keys or W/A/S/D -> move
    R                     -> restart

import random
import tkinter as tk

CELL = 32
TICK_MS = 170

# '#' = wall, '.' = dot, ' ' = empty
MAZE = [
    "###################",
    "#........#........#",
    "#.##.###.#.###.##.#",
    "#.................#",
    "#.##.#.#####.#.##.#",
    "#....#...#...#....#",
    "####.### # ###.####",
    "#.......   .......#",
    "####.###.#.###.####",
    "#....#...#...#....#",
    "#.##.#.#####.#.##.#",
    "#.................#",
    "#.##.###.#.###.##.#",
    "#........#........#",
    "###################",
]

ROWS = len(MAZE)
COLS = len(MAZE[0])

PAC_START = (11, 9)
GHOST_STARTS = [(7, 8), (7, 9), (7, 10)]
GHOST_COLORS = ["red", "pink", "cyan"]

DIRS = {
    "Up": (-1, 0),
    "Down": (1, 0),
    "Left": (0, -1),
    "Right": (0, 1),
    "w": (-1, 0),
    "s": (1, 0),
    "a": (0, -1),
    "d": (0, 1),
}
ANGLE = {(0, 1): 0, (-1, 0): 90, (0, -1): 180, (1, 0): 270}


class Game:
    def __init__(self, root):
        self.root = root
        root.title("Pacman")
        self.canvas = tk.Canvas(
            root, width=COLS * CELL, height=ROWS * CELL + 40, bg="black",
            highlightthickness=0,
        )
        self.canvas.pack()
        root.bind("<Key>", self.on_key)
        self.reset()
        self.tick()

    def reset(self):
        self.grid = [list(row) for row in MAZE]
        self.pac = list(PAC_START)
        self.dir = (0, 0)
        self.next_dir = (0, 0)
        self.ghosts = [
            {"pos": list(p), "dir": (0, 0), "color": c}
            for p, c in zip(GHOST_STARTS, GHOST_COLORS)
        ]
        self.score = 0
        self.lives = 3
        self.mouth = True
        self.state = "playing"  # playing / won / lost
        self.dots_left = sum(row.count(".") for row in self.grid)

    # ---------- input ----------
    def on_key(self, event):
        if event.keysym in DIRS:
            self.next_dir = DIRS[event.keysym]
        elif event.char in DIRS:
            self.next_dir = DIRS[event.char]
        elif event.char.lower() == "r":
            self.reset()

    # ---------- helpers ----------
    def is_free(self, r, c):
        return 0 <= r < ROWS and 0 <= c < COLS and self.grid[r][c] != "#"

    def lose_life(self):
        self.lives -= 1
        if self.lives <= 0:
            self.state = "lost"
            return
        self.pac = list(PAC_START)
        self.dir = (0, 0)
        self.next_dir = (0, 0)
        for g, p in zip(self.ghosts, GHOST_STARTS):
            g["pos"] = list(p)
            g["dir"] = (0, 0)

    def hit_ghost(self):
        return any(g["pos"] == self.pac for g in self.ghosts)

    # ---------- game logic ----------
    def move_pacman(self):
        r, c = self.pac
        # try the wanted direction first, otherwise keep going straight
        nr, nc = r + self.next_dir[0], c + self.next_dir[1]
        if self.next_dir != (0, 0) and self.is_free(nr, nc):
            self.dir = self.next_dir
        nr, nc = r + self.dir[0], c + self.dir[1]
        if self.dir != (0, 0) and self.is_free(nr, nc):
            self.pac = [nr, nc]
            if self.grid[nr][nc] == ".":
                self.grid[nr][nc] = " "
                self.score += 10
                self.dots_left -= 1
                if self.dots_left == 0:
                    self.state = "won"

    def move_ghost(self, g):
        r, c = g["pos"]
        options = []
        for d in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if self.is_free(r + d[0], c + d[1]):
                options.append(d)
        reverse = (-g["dir"][0], -g["dir"][1])
        if len(options) > 1 and reverse in options:
            options.remove(reverse)
        if not options:
            return
        if random.random() < 0.6:
            # chase: pick the direction that gets closest to Pacman
            def dist(d):
                return abs(r + d[0] - self.pac[0]) + abs(c + d[1] - self.pac[1])
            d = min(options, key=dist)
        else:
            d = random.choice(options)
        g["dir"] = d
        g["pos"] = [r + d[0], c + d[1]]

    def tick(self):
        if self.state == "playing":
            self.mouth = not self.mouth
            old_pac = list(self.pac)
            self.move_pacman()
            if self.state == "playing" and self.hit_ghost():
                self.lose_life()
            if self.state == "playing":
                old_ghosts = [list(g["pos"]) for g in self.ghosts]
                for g in self.ghosts:
                    self.move_ghost(g)
                # collision (same cell, or swapped places)
                for g, old in zip(self.ghosts, old_ghosts):
                    if g["pos"] == self.pac or (g["pos"] == old_pac and old == self.pac):
                        self.lose_life()
                        break
        self.draw()
        self.root.after(TICK_MS, self.tick)

    # ---------- drawing ----------
    def draw(self):
        cv = self.canvas
        cv.delete("all")
        for r in range(ROWS):
            for c in range(COLS):
                x, y = c * CELL, r * CELL
                ch = self.grid[r][c]
                if ch == "#":
                    cv.create_rectangle(x + 2, y + 2, x + CELL - 2, y + CELL - 2,
                                        fill="#1a1aa6", outline="#4d4dff")
                elif ch == ".":
                    cv.create_oval(x + 13, y + 13, x + 19, y + 19,
                                   fill="white", outline="")

        # Pacman
        x, y = self.pac[1] * CELL, self.pac[0] * CELL
        angle = ANGLE.get(self.dir, 0)
        if self.mouth:
            cv.create_arc(x + 3, y + 3, x + CELL - 3, y + CELL - 3,
                          start=angle + 30, extent=300, fill="yellow", outline="")
        else:
            cv.create_oval(x + 3, y + 3, x + CELL - 3, y + CELL - 3,
                           fill="yellow", outline="")

        # Ghosts
        for g in self.ghosts:
            gx, gy = g["pos"][1] * CELL, g["pos"][0] * CELL
            cv.create_oval(gx + 3, gy + 3, gx + CELL - 3, gy + CELL - 3,
                           fill=g["color"], outline="")
            cv.create_rectangle(gx + 3, gy + CELL // 2, gx + CELL - 3, gy + CELL - 3,
                                fill=g["color"], outline="")
            for ex in (gx + 10, gx + 22):
                cv.create_oval(ex - 3, gy + 9, ex + 3, gy + 17, fill="white", outline="")
                cv.create_oval(ex - 1, gy + 11, ex + 1, gy + 15, fill="blue", outline="")

        # Score bar
        cv.create_text(10, ROWS * CELL + 20, anchor="w", fill="white",
                       font=("Arial", 14, "bold"),
                       text=f"Score: {self.score}    Lives: {self.lives}")

        if self.state != "playing":
            msg = "YOU WIN!" if self.state == "won" else "GAME OVER"
            cv.create_text(COLS * CELL // 2, ROWS * CELL // 2, fill="yellow",
                           font=("Arial", 36, "bold"), text=msg)
            cv.create_text(COLS * CELL // 2, ROWS * CELL // 2 + 45, fill="white",
                           font=("Arial", 14), text="Press R to play again")


if __name__ == "__main__":
    root = tk.Tk()
    root.resizable(False, False)
    Game(root)
    root.mainloop()