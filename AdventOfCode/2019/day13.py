from libs import *
from intcode import IntCode
import sys

# Parse input

program = [int(n) for n in read("i").split(",")]

if read.from_example:
    print_error("No example for this day.")
    sys.exit(0)

## Breakout Game Visualizer (credits to gemini)

# Customizable settings
DELAY_MS = 100
MIN_DELAY_MS = 5
MAX_DELAY_MS = 1000
DELAY_STEP_MS = 5
TILE_WIDTH = 30
TILE_HEIGHT = 16
TRAIL_LENGTH = 8
HUD_HEIGHT = 36

# Tile convention
EMPTY = 0
WALL = 1
BLOCK = 2
PADDLE = 3
BALL = 4

# Color palette (RGB)
BG_COLOR = (18, 18, 28)
HUD_BG_COLOR = (12, 12, 20)
HUD_BORDER_COLOR = (40, 44, 62)
TEXT_COLOR = (230, 234, 245)
MUTED_TEXT_COLOR = (130, 140, 165)
PAUSE_COLOR = (255, 196, 87)
VICTORY_COLOR = (74, 222, 128)
WALL_COLOR = (75, 85, 105)
PADDLE_COLOR = (66, 135, 245)
BALL_COLOR = (255, 255, 255)
SHADOW_COLOR = (8, 8, 14)

# Distinct row colors for block tiles (cycles automatically if there are more rows)
BLOCK_PALETTE = [
    (235, 87, 87),  # Coral Red
    (242, 153, 74),  # Warm Orange
    (242, 201, 76),  # Amber Yellow
    (39, 174, 96),  # Emerald Green
    (45, 156, 219),  # Sky Blue
    (155, 81, 224),  # Soft Purple
    (232, 93, 159),  # Rose Pink
]


class BreakoutVisualizer:
    def __init__(
        self,
        grid_width,
        grid_height,
        paused=False,
        tile_width=TILE_WIDTH,
        tile_height=TILE_HEIGHT,
        delay_ms=DELAY_MS,
        min_delay_ms=MIN_DELAY_MS,
        max_delay_ms=MAX_DELAY_MS,
        delay_step_ms=DELAY_STEP_MS,
        trail_length=TRAIL_LENGTH,
        hud_height=HUD_HEIGHT,
        block_palette=None,
    ):
        import pygame

        self.pygame = pygame
        self.pygame.init()
        self.tile_width = tile_width
        self.tile_height = tile_height
        self.delay_ms = delay_ms
        self.min_delay_ms = min_delay_ms
        self.max_delay_ms = max_delay_ms
        self.delay_step_ms = delay_step_ms
        self.hud_height = hud_height
        self.paused = paused
        self.step_requested = False
        self.block_palette = block_palette or BLOCK_PALETTE

        self.width = grid_width * tile_width
        self.grid_height_px = grid_height * tile_height
        self.height = self.grid_height_px + self.hud_height

        self.screen = self.pygame.display.set_mode((self.width, self.height))
        self.pygame.display.set_caption("Advent of Code 2019 - Day 13")

        # Fonts for the top HUD
        self.font = self.pygame.font.SysFont("sfpro,arial,sans-serif", 18, bold=True)
        self.small_font = self.pygame.font.SysFont("sfpro,arial,sans-serif", 14)
        self.victory_font = self.pygame.font.SysFont(
            "sfpro,arial,sans-serif", 42, bold=True
        )

        # Keep track of the ball's recent pixel centers for the trail effect
        self.ball_trail = deque(maxlen=trail_length)

        # Transparent overlay surface for the fading ball trail (covers grid area)
        self.trail_surface = self.pygame.Surface(
            (self.width, self.grid_height_px), self.pygame.SRCALPHA
        )

        # Reusable glossy top highlight strip for block tiles
        self.block_highlight = self._create_block_highlight()

    def _create_block_highlight(self):
        """Creates a semi-transparent white top gloss strip scaled to tile width/height."""
        pad = 2
        block_w = max(4, self.tile_width - pad * 2 - 4)
        gloss_h = max(3, (self.tile_height - pad * 2) // 4)
        surface = self.pygame.Surface((block_w, gloss_h), self.pygame.SRCALPHA)
        self.pygame.draw.rect(
            surface,
            (255, 255, 255, 70),
            (0, 0, block_w, gloss_h),
            border_radius=max(2, gloss_h // 2),
        )
        return surface

    def _get_block_color(self, row_index):
        """Returns a consistent, distinct color for a given grid row."""
        return self.block_palette[row_index % len(self.block_palette)]

    def _draw_hud(self, score):
        """Draws the top bar with optional score, current delay, and pause indicator."""
        self.pygame.draw.rect(
            self.screen, HUD_BG_COLOR, (0, 0, self.width, self.hud_height)
        )
        self.pygame.draw.line(
            self.screen,
            HUD_BORDER_COLOR,
            (0, self.hud_height - 1),
            (self.width, self.hud_height - 1),
            1,
        )

        # Left: Score (if provided)
        if score is not None:
            score_surface = self.font.render(f"SCORE: {score}", True, TEXT_COLOR)
            score_rect = score_surface.get_rect(midleft=(12, self.hud_height // 2))
            self.screen.blit(score_surface, score_rect)

        # Center: Current delay readout
        delay_surface = self.small_font.render(f"{self.delay_ms} ms", True, TEXT_COLOR)
        delay_rect = delay_surface.get_rect(
            center=(self.width // 2, self.hud_height // 2)
        )
        self.screen.blit(delay_surface, delay_rect)

        # Right: Pause badge (with step hint) or control hint
        if self.paused:
            status_surface = self.small_font.render(
                "PAUSED (→ Step)", True, PAUSE_COLOR
            )
        else:
            status_surface = self.small_font.render(
                "SPACE / ↑↓", True, MUTED_TEXT_COLOR
            )
        status_rect = status_surface.get_rect(
            midright=(self.width - 12, self.hud_height // 2)
        )
        self.screen.blit(status_surface, status_rect)

    def _draw_frame(self, grid: Grid, score, update_trail=True):
        """Draws the HUD and the 2D grid onto the screen."""
        self.screen.fill(BG_COLOR)
        self._draw_hud(score)

        ball_center = None
        tw = self.tile_width
        th = self.tile_height
        pad = 2
        y_offset = self.hud_height

        # 1. Draw walls, blocks, and paddle from the grid
        for y, row in enumerate(grid.rows()):
            row_block_color = self._get_block_color(y)

            for x, tile in enumerate(row):
                if tile == EMPTY:
                    continue

                px = x * tw
                py = y * th + y_offset

                if tile == WALL:
                    self.pygame.draw.rect(
                        self.screen,
                        WALL_COLOR,
                        (px + 1, py + 1, tw - 2, th - 2),
                        border_radius=4,
                    )

                elif tile == BLOCK:
                    # Drop shadow
                    self.pygame.draw.rect(
                        self.screen,
                        SHADOW_COLOR,
                        (px + pad + 2, py + pad + 2, tw - pad * 2, th - pad * 2),
                        border_radius=5,
                    )
                    # Main block body
                    self.pygame.draw.rect(
                        self.screen,
                        row_block_color,
                        (px + pad, py + pad, tw - pad * 2, th - pad * 2),
                        border_radius=5,
                    )
                    # Subtle glossy top highlight strip
                    self.screen.blit(
                        self.block_highlight,
                        (px + pad + 2, py + pad + 2),
                    )

                elif tile == PADDLE:
                    paddle_h = max(6, th // 2)
                    paddle_y = py + (th - paddle_h) // 2
                    self.pygame.draw.rect(
                        self.screen,
                        SHADOW_COLOR,
                        (px + 2, paddle_y + 3, tw, paddle_h),
                        border_radius=5,
                    )
                    self.pygame.draw.rect(
                        self.screen,
                        PADDLE_COLOR,
                        (px, paddle_y, tw, paddle_h),
                        border_radius=5,
                    )

                elif tile == BALL:
                    ball_center = (px + tw // 2, y * th + th // 2)

        # 2. Update and draw the ball trail
        if update_trail and ball_center is not None:
            self.ball_trail.append(ball_center)

        self.trail_surface.fill((0, 0, 0, 0))
        trail_count = len(self.ball_trail)
        # Scale ball radius using the smaller tile dimension so it stays inside the cell
        ball_radius = max(4, (min(tw, th) // 2) - 2)

        for index, (tx, ty) in enumerate(self.ball_trail):
            ratio = (index + 1) / trail_count
            alpha = int(120 * ratio)
            radius = max(2, int(ball_radius * ratio * 0.9))
            self.pygame.draw.circle(
                self.trail_surface, (*BALL_COLOR, alpha), (tx, ty), radius
            )
        self.screen.blit(self.trail_surface, (0, y_offset))

        # 3. Draw the ball itself
        if ball_center is not None:
            self.pygame.draw.circle(
                self.screen,
                BALL_COLOR,
                (ball_center[0], ball_center[1] + y_offset),
                ball_radius,
            )

        self.pygame.display.flip()

    def _poll_events(self):
        """Processes quit, Spacebar, Right Arrow, and Up/Down events."""
        for event in self.pygame.event.get():
            if event.type == self.pygame.QUIT:
                self.close()
                return False
            if event.type == self.pygame.KEYDOWN:
                if event.key == self.pygame.K_SPACE:
                    self.paused = not self.paused
                    self.step_requested = False
                elif event.key == self.pygame.K_RIGHT and self.paused:
                    self.step_requested = True
                elif event.key == self.pygame.K_UP:
                    self.delay_ms = max(
                        self.min_delay_ms, self.delay_ms - self.delay_step_ms
                    )
                elif event.key == self.pygame.K_DOWN:
                    self.delay_ms = min(
                        self.max_delay_ms, self.delay_ms + self.delay_step_ms
                    )
        return True

    def _wait_while_paused(self, grid, score):
        """Blocks until unpaused, Right Arrow is pressed, or window is closed."""
        while self.paused and not self.step_requested:
            if not self._poll_events():
                return False
            self._draw_frame(grid, score, update_trail=False)
            self.pygame.time.wait(50)
        return True

    def _wait_ms(self, duration_ms):
        """Waits for duration_ms while keeping the window responsive to quit events."""
        elapsed = 0
        while elapsed < duration_ms:
            for event in self.pygame.event.get():
                if event.type == self.pygame.QUIT:
                    self.close()
                    return False
            step = min(25, duration_ms - elapsed)
            self.pygame.time.wait(step)
            elapsed += step
        return True

    def render(self, grid, score=None):
        """
        Renders the 2D grid (and optional score), then waits for delay_ms.
        Controls:
          - Spacebar: pause/resume
          - Right Arrow (while paused): advance by one frame
          - Up/Down Arrows: decrease/increase delay_ms
        Returns False if the user closed the window, True otherwise.
        """
        if not self._poll_events():
            return False

        self._draw_frame(grid, score, update_trail=True)

        # If paused (or just finished a single step), wait here
        if self.paused:
            self.step_requested = False
            return self._wait_while_paused(grid, score)

        # Wait delay_ms in small chunks so controls remain responsive
        elapsed = 0
        chunk_ms = 25
        last_delay = self.delay_ms
        while elapsed < self.delay_ms:
            step = min(chunk_ms, self.delay_ms - elapsed)
            self.pygame.time.wait(step)
            elapsed += step
            if not self._poll_events():
                return False
            if self.delay_ms != last_delay:
                last_delay = self.delay_ms
                self._draw_frame(grid, score, update_trail=False)
            if self.paused:
                return self._wait_while_paused(grid, score)

        return True

    def victory(self, message, duration_ms=3000):
        """Displays final score."""
        # Capture the current frame so we can toggle the text cleanly over it
        base_frame = self.screen.copy()

        # Subtle dark backdrop over the grid area so the text pops clearly
        overlay = self.pygame.Surface((self.width, self.height), self.pygame.SRCALPHA)
        overlay.fill((12, 12, 20, 170))

        text_surface = self.victory_font.render(message, True, VICTORY_COLOR)
        text_rect = text_surface.get_rect(
            center=(self.width // 2, self.hud_height + self.grid_height_px // 2)
        )

        # Show message
        self.screen.blit(base_frame, (0, 0))
        self.screen.blit(overlay, (0, 0))
        self.screen.blit(text_surface, text_rect)
        self.pygame.display.flip()
        if not self._wait_ms(duration_ms):
            return

        self.close()

    def close(self):
        self.pygame.quit()


## Player (real solution)


class Player:
    def __init__(self, display=False, paused=False):
        self.display = display
        self.paused = paused
        self.score = None

    def play(self, quarters=None):
        ic = IntCode(program, self)
        # Insert coins
        if quarters:
            ic.program[0] = quarters

        self.runner = ic.runner()
        self.grid = None
        self.visited = {}

        self._receive_grid()

        if self.grid is None:
            self._create_grid()

        return self

    def __iter__(self):
        return self

    def __next__(self):
        if self.grid is None:
            self._create_grid()

        if self.display:
            self.display = self.visualizer.render(self.grid, self.score)

        return sign(self.ball.x - self.paddle.x)

    def _receive_grid(self):
        for x, y, t in batched(self.runner, 3):
            if x == -1 and y == 0:
                self.score = t
            elif t == BALL:
                self.ball = Point(x, y)
            elif t == PADDLE:
                self.paddle = Point(x, y)

            if self.grid is None:
                self.visited[Point(x, y)] = t
            else:
                self.grid[Point(x, y)] = t

    def _create_grid(self):
        _, p_size = Point.clipping_box(self.visited.keys())
        self.grid = Grid.of_size(p_size.x, p_size.y).fill(EMPTY)
        for p, t in self.visited.items():
            self.grid[p] = t

        if self.display:
            self.visualizer = BreakoutVisualizer(p_size.x, p_size.y, paused=self.paused)
            self.display = self.visualizer.render(self.grid, self.score)

    def victory(self):
        if self.display:
            self.visualizer.victory(str(self.score))
        return self

    def close(self):
        if self.display:
            self.visualizer.close()
        return self


# Part 1

part_one(Player(display=False, paused=True).play().close().grid.count(BLOCK))

# Part 2

part_two(Player(display=False, paused=False).play(2).victory().score)
