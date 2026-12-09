"""Flappy Bird, an offline Tkinter arcade game. Run with python3 flappy_bird.py."""

import math
import random
import time
from dataclasses import dataclass
from pathlib import Path
import tkinter as tk
from tkinter import ttk


WIDTH, HEIGHT, FLOOR = 460, 540, 515
GRASS_TILE, SCENERY_TILE = 192, 640
GRASS_PATCHES = (
    (0, 29, "#6aa84e"), (36, 19, "#a2cb62"), (62, 42, "#548b40"),
    (113, 24, "#8bc658"), (145, 35, "#6c9e45"), (185, 7, "#a2cb62"),
)
BIRD_X, RADIUS, OBSTACLE_WIDTH = 105, 12, 62
GAPS_PER_PHASE = 10
THEMES = ("Green Pipes", "Canyon", "Timber", "Skyscrapers", "Ice")
FORWARD_SPEEDS = {"Easy": 130, "Medium": 170, "Hard": 215}
SKY_TRANSITION_SECONDS = 2.0
WINGBEAT_SECONDS = 0.18
POTATO_SECONDS = 0.65
SCORE_FILE = Path.home() / ".mothlight-desktop-best"


@dataclass
class Obstacle:
    x: float
    top: float
    gap: float
    index: int = 0
    theme: int = 0
    passed: bool = False


class FlappyBird:
    def __init__(self, root):
        self.root = root
        root.title("Flappy Bird")
        root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, highlightthickness=0)
        self.canvas.pack()
        self.stars = [(random.randrange(WIDTH), random.randrange(FLOOR),
                       random.uniform(0.5, 1.7)) for _ in range(60)]
        try:
            self.best = max(0, int(SCORE_FILE.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            self.best = 0

        self.state = "ready"
        self.flap_held = set()
        controls = tk.Frame(root, bg="#181428")
        controls.pack(fill="x")
        tk.Label(controls, text="Difficulty", bg="#181428", fg="#fff4dc").pack(
            side="left", padx=(12, 6), pady=6
        )
        self.difficulty = ttk.Combobox(controls, values=tuple(FORWARD_SPEEDS),
                                      state="readonly", width=9, takefocus=False)
        self.difficulty.set("Medium")
        self.difficulty.pack(side="left")
        self.theme_label = tk.Label(controls, bg="#181428", fg="#ffd7ae")
        self.theme_label.pack(side="right", padx=12)
        self.potato_enabled = tk.BooleanVar(master=root, value=True)
        tk.Checkbutton(controls, text="Potato surprise", variable=self.potato_enabled,
                       command=self.schedule_potato, bg="#181428", fg="#fff4dc",
                       activebackground="#181428", activeforeground="#fff4dc",
                       selectcolor="#302542", takefocus=False).pack(side="left", padx=8)
        self.difficulty.bind("<<ComboboxSelected>>", lambda _event: self.canvas.focus_set())
        self.reset()
        self.canvas.bind("<Button-1>", self.flap)
        root.bind("<KeyPress>", self.key_down)
        root.bind("<KeyRelease>", self.key_up)
        root.bind("<FocusOut>", self.focus_out)
        tk.Label(root, text="Space / Up / click to flap     P pause     R restart",
                 bg="#181428", fg="#fff4dc", pady=8).pack(fill="x")
        self.last_frame = time.perf_counter()
        self.frame()

    def new_obstacle(self, x, index):
        gap = max(122, 156 - self.score * 1.8)
        theme = (index // GAPS_PER_PHASE) % len(THEMES)
        return Obstacle(x, random.uniform(65, FLOOR - gap - 65), gap, index, theme)

    def reset(self):
        self.forward_speed = FORWARD_SPEEDS[self.difficulty.get()]
        self.y = 250
        self.velocity = 0
        self.score = 0
        self.theme_label.configure(text=THEMES[0])
        self.daylight = 0.0
        self.wingbeat = 0.0
        self.ground_offset = 0.0
        self.scenery_offset = 0.0
        self.schedule_potato()
        self.obstacles = [self.new_obstacle(WIDTH + 20, 0)]

    def flap(self, _event=None):
        if self.state == "paused":
            self.state = "flying"
        elif self.state != "flying":
            self.reset()
            self.state = "flying"
        self.difficulty.configure(state="disabled")
        self.canvas.focus_set()
        self.velocity = -305
        self.wingbeat = WINGBEAT_SECONDS

    def key_down(self, event):
        if getattr(event, "widget", None) is self.difficulty:
            return
        key = event.keysym.lower()
        if key in {"space", "up", "p", "r"}:
            if key in self.flap_held:
                return
            self.flap_held.add(key)
            if key == "p":
                if self.state == "flying":
                    self.state = "paused"
                elif self.state == "paused":
                    self.state = "flying"
            elif key == "r":
                self.state = "ready"
                self.flap()
            else:
                self.flap()

    def key_up(self, event):
        self.flap_held.discard(event.keysym.lower())

    def focus_out(self, _event):
        self.flap_held.clear()
        if self.state == "flying":
            self.state = "paused"

    def update(self, dt):
        self.velocity += 950 * dt
        self.y += self.velocity * dt
        if self.y - RADIUS <= 0 or self.y + RADIUS >= FLOOR:
            self.state = "over"
            self.difficulty.configure(state="readonly")
            return

        speed = self.forward_speed + min(self.score * 3, 70)
        self.ground_offset = (self.ground_offset + speed * dt) % GRASS_TILE
        self.scenery_offset = (self.scenery_offset + speed * 0.62 * dt) % SCENERY_TILE
        for obstacle in self.obstacles:
            obstacle.x -= speed * dt
            right = obstacle.x + OBSTACLE_WIDTH
            overlaps = BIRD_X + RADIUS > obstacle.x and BIRD_X - RADIUS < right
            outside_gap = (self.y - RADIUS < obstacle.top
                           or self.y + RADIUS > obstacle.top + obstacle.gap)
            if overlaps and outside_gap:
                self.state = "over"
                self.difficulty.configure(state="readonly")
                return
            if not obstacle.passed and right < BIRD_X - RADIUS:
                obstacle.passed = True
                self.score += 1
                self.theme_label.configure(text=THEMES[(self.score // GAPS_PER_PHASE) % len(THEMES)])
                if self.score > self.best:
                    self.best = self.score
                    try:
                        SCORE_FILE.write_text(str(self.best), encoding="utf-8")
                    except OSError:
                        pass

        if self.obstacles[-1].x < WIDTH - 210:
            self.obstacles.append(self.new_obstacle(WIDTH + 10, self.obstacles[-1].index + 1))
        if self.obstacles[0].x + OBSTACLE_WIDTH < 0:
            self.obstacles.pop(0)

    def oval(self, x, y, rx, ry, color):
        self.canvas.create_oval(x - rx, y - ry, x + rx, y + ry, fill=color, outline="")

    def draw_obstacle(self, x, mount, face, theme):
        direction = 1 if face > mount else -1
        length = abs(face - mount)
        w = OBSTACLE_WIDTH

        def rect(left, top, width, height, color):
            start = mount + direction * top
            end = start + direction * height
            self.canvas.create_rectangle(x + left, min(start, end),
                                         x + left + width, max(start, end),
                                         fill=color, outline="")

        def polygon(color, *points):
            self.canvas.create_polygon(
                *((x + left, mount + direction * top) for left, top in points), fill=color
            )

        def rock(base, highlight, shadow):
            polygon(base, (0, 0), (w, 0), (w - 6, length * 0.39),
                    (w, length * 0.62), (w, length), (0, length),
                    (5, length * 0.77), (0, length * 0.53))
            polygon(highlight, (4, length * 0.52), (w - 9, length * 0.29),
                    (w - 12, length * 0.55))
            polygon(shadow, (7, length * 0.84), (w - 4, length * 0.58),
                    (w - 15, length * 0.91))
            rect(0, length - 5, w, 5, highlight)

        if theme == 1:
            rock("#ae6247", "#e5a56e", "#763f3c")
        elif theme == 2:
            rect(0, 0, w, length, "#865336")
            for left in range(5, w, 13):
                rect(left, 0, 3, length, "#623527")
            for top in range(16, int(length) - 8, 26):
                rect(20, top, 23, 3, "#ad7549")
            rect(0, length - 9, w, 9, "#d4a36a")
            rect(7, length - 5, w - 14, 2, "#996139")
        elif theme == 3:
            rect(0, 0, w, length, "#324456")
            for top in range(6, int(length) - 12, 14):
                for left in range(6, w - 7, 14):
                    color = "#80b3c9" if (left + top) % 3 else "#f5cb75"
                    rect(left, top, 8, 8, color)
            rect(0, length - 6, w, 6, "#a2b3c2")
        elif theme == 4:
            rock("#67adc9", "#cbf6fb", "#3c7b9f")
        else:
            rect(5, 0, w - 10, length, "#34894d")
            rect(12, 0, 8, length - 12, "#7bc861")
            rect(w - 14, 0, 9, length - 12, "#23633e")
            rect(0, length - 13, w, 13, "#23633e")
            rect(2, length - 11, w - 4, 8, "#59ae58")
            rect(7, length - 11, 9, 8, "#91d773")

    def schedule_potato(self):
        self.potato_timer = random.uniform(9, 17) + POTATO_SECONDS

    def advance_animation(self, dt):
        if self.potato_enabled.get():
            self.potato_timer -= dt
            if self.potato_timer <= 0:
                self.schedule_potato()
        target = (self.score // GAPS_PER_PHASE) % 2
        change = dt / SKY_TRANSITION_SECONDS
        self.daylight += max(-change, min(change, target - self.daylight))
        self.wingbeat = max(0.0, self.wingbeat - dt)

    def draw_sky(self):
        def blend(night, day):
            return "#" + "".join(
                f"{round(a + (b - a) * self.daylight):02x}"
                for a, b in zip(night, day)
            )

        sky = (37, 32, 62)
        daylight_sky = (130, 201, 235)
        color = blend(sky, daylight_sky)
        self.canvas.create_rectangle(0, 0, WIDTH, FLOOR, fill=color, outline="")
        if self.daylight < 1:
            star_color = blend((245, 214, 224), daylight_sky)
            for x, y, radius in self.stars:
                self.oval(x, y, radius, radius, star_color)
            self.oval(357, 91, 40, 40, blend((255, 215, 174), daylight_sky))
            self.oval(374, 78, 35, 35, color)
        if self.daylight > 0:
            sun_x = 357 + (1 - self.daylight) * 150
            self.oval(sun_x, 91, 47, 47, blend(sky, (255, 236, 159)))
            self.oval(sun_x, 91, 34, 34, blend(sky, (255, 200, 89)))
            cloud = blend(sky, (246, 250, 255))
            for x, y in ((85, 108), (244, 171), (382, 247)):
                self.oval(x, y, 44, 13, cloud)
                self.oval(x - 13, y - 10, 22, 16, cloud)
                self.oval(x + 13, y - 7, 18, 14, cloud)

    def draw_scenery(self):
        for start in range(0, WIDTH + SCENERY_TILE, SCENERY_TILE):
            tile = start - self.scenery_offset
            for offset, scale in ((105, 1), (426, 0.76), (602, 0.87)):
                x = tile + offset
                self.canvas.create_rectangle(x - 3 * scale, FLOOR - 28 * scale,
                                             x + 3 * scale, FLOOR, fill="#655041", outline="")
                self.oval(x, FLOOR - 34 * scale, 17 * scale, 19 * scale, "#2e6354")
                self.oval(x - 4 * scale, FLOOR - 41 * scale, 11 * scale, 12 * scale, "#457c60")
            for offset, scale in ((34, 0.8), (228, 1), (263, 0.68), (480, 0.88)):
                x = tile + offset
                self.oval(x, FLOOR - 6 * scale, 19 * scale, 8 * scale, "#365d46")
                self.oval(x - 4 * scale, FLOOR - 11 * scale, 10 * scale, 8 * scale, "#5b8b55")
                self.oval(x + 7 * scale, FLOOR - 9 * scale, 9 * scale, 6 * scale, "#4b794d")

    def draw_ground(self):
        canvas = self.canvas
        canvas.create_rectangle(0, FLOOR, WIDTH, HEIGHT, fill="#655041", outline="")
        canvas.create_rectangle(0, FLOOR, WIDTH, FLOOR + 10, fill="#3e793e", outline="")
        canvas.create_rectangle(0, FLOOR + 10, WIDTH, FLOOR + 13, fill="#8f7155", outline="")
        for start in range(0, WIDTH + GRASS_TILE, GRASS_TILE):
            tile = start - self.ground_offset
            for offset, width, color in GRASS_PATCHES:
                x = tile + offset
                canvas.create_rectangle(x, FLOOR + 2, x + width, FLOOR + 7,
                                        fill=color, outline="")
                for blade in range(3, width - 2, 7):
                    canvas.create_polygon(x + blade - 2, FLOOR + 4,
                                          x + blade, FLOOR + blade % 3,
                                          x + blade + 3, FLOOR + 4, fill=color)

    def draw_bird(self):
        wing_phase = self.wingbeat / WINGBEAT_SECONDS
        wing_lift = -12 * math.sin(math.pi * wing_phase) - 5 * wing_phase
        pitch = max(-0.3, min(1.05, self.velocity / 340))
        cosine, sine = math.cos(pitch), math.sin(pitch)

        def shape(color, points):
            rotated = [(BIRD_X + x * cosine - y * sine,
                        self.y + x * sine + y * cosine) for x, y in points]
            self.canvas.create_polygon(*rotated, fill=color)

        def ellipse(x, y, rx, ry, color, angle=0):
            ca, sa = math.cos(angle), math.sin(angle)
            points = []
            for index in range(24):
                phase = math.tau * index / 24
                dx, dy = rx * math.cos(phase), ry * math.sin(phase)
                points.append((x + dx * ca - dy * sa, y + dx * sa + dy * ca))
            shape(color, points)

        shape("#176969", [(-7, -2), (-23, -8), (-17, 5)])
        ellipse(-2, 1, 13, 10, "#248b81")
        ellipse(3, 5, 9, 6, "#ffe4ad")
        ellipse(7, -4, 9, 8, "#56c1ad")
        shape("#ec8b30", [(13, -5), (24, -1), (13, 2)])
        ellipse(-6, wing_lift, 9, 4, "#176969", angle=-0.5)
        ellipse(10, -6, 3.2, 3.2, "#152942")
        ellipse(11, -7, 1, 1, "#ffffff")

    def draw_potato(self):
        x = BIRD_X + 108
        y = max(100, min(FLOOR - 70, self.y - 5))
        progress = 1 - self.potato_timer / POTATO_SECONDS
        scale = 0.65 + 0.4 * min(1, progress * 12)

        def oval(dx, dy, rx, ry, color):
            self.oval(x + dx * scale, y + dy * scale, rx * scale, ry * scale, color)

        oval(0, 0, 52, 39, "#61422c")
        oval(-1, -3, 48, 35, "#d6a461")
        oval(-29, -11, 4, 3, "#9d6c3e")
        oval(33, 14, 4, 3, "#9d6c3e")
        for dx in (-16, 16):
            oval(dx, -12, 8, 10, "#fff3d4")
            oval(dx - 2, -11, 3, 5, "#171312")
        points = ((0, 5), (-10, -5), (-26, 13), (-39, 3), (-35, 25),
                  (-14, 24), (0, 14), (14, 24), (35, 25), (39, 3), (26, 13), (10, -5))
        self.canvas.create_polygon(*((x + dx * scale, y + dy * scale) for dx, dy in points),
                                   smooth=True, fill="#171312")

    def draw(self):
        canvas = self.canvas
        canvas.delete("all")
        self.draw_sky()
        self.draw_scenery()
        for obstacle in self.obstacles:
            gap_end = obstacle.top + obstacle.gap
            self.draw_obstacle(obstacle.x, 0, obstacle.top, obstacle.theme)
            self.draw_obstacle(obstacle.x, FLOOR, gap_end, obstacle.theme)
        self.draw_ground()
        if (self.state == "flying" and self.potato_enabled.get() and self.potato_timer <= POTATO_SECONDS):
            self.draw_potato()
        self.draw_bird()
        canvas.create_rectangle(10, 10, 225, 58, fill="#181428", outline="")
        canvas.create_text(20, 24, text="Flappy Bird", anchor="w", fill="#fff4dc",
                           font=("TkDefaultFont", 13, "bold"))
        canvas.create_text(20, 45, text=f"Score {self.score}    Best {self.best}",
                           anchor="w", fill="#ffd7ae", font=("TkDefaultFont", 10))

        if self.state != "flying":
            heading, prompt = {
                "ready": ("Fly by moonlight", "Space or click to start. Themes change every 10 gaps."),
                "paused": ("Flight paused", "Press P, Space or click to continue"),
                "over": ("Flight ended", "Press Space or click to fly again"),
            }[self.state]
            canvas.create_rectangle(40, 192, 420, 302, fill="#181428", outline="#a481a4")
            canvas.create_text(230, 225, text=heading, fill="#fff4dc",
                               font=("TkDefaultFont", 22, "bold"))
            canvas.create_text(230, 270, text=prompt, fill="#ffd7ae",
                               font=("TkDefaultFont", 11))

    def frame(self):
        now = time.perf_counter()
        if self.state == "flying":
            dt = min(now - self.last_frame, 0.025)
            self.update(dt)
            self.advance_animation(dt)
        self.last_frame = now
        self.draw()
        self.root.after(16, self.frame)


if __name__ == "__main__":
    root = tk.Tk()
    FlappyBird(root)
    root.mainloop()












