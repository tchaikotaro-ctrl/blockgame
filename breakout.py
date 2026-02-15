#!/usr/bin/env python3
import curses
import random
import time

FPS = 60
FRAME_DELAY = 1.0 / FPS
PADDLE_WIDTH = 9
PADDLE_SPEED = 2
BALL_START_SPEED_Y = -1
BLOCK_ROWS = 6
BLOCK_COLS = 10
BLOCK_WIDTH = 6
BLOCK_HEIGHT = 1
BLOCK_TOP_MARGIN = 3
SIDE_MARGIN = 2


def init_blocks(screen_width: int):
    blocks = []
    total_block_width = BLOCK_COLS * BLOCK_WIDTH
    start_x = max(SIDE_MARGIN, (screen_width - total_block_width) // 2)
    for row in range(BLOCK_ROWS):
        y = BLOCK_TOP_MARGIN + row * (BLOCK_HEIGHT + 1)
        for col in range(BLOCK_COLS):
            x = start_x + col * BLOCK_WIDTH
            blocks.append({"x": x, "y": y, "alive": True})
    return blocks


def draw_block(stdscr, block):
    if not block["alive"]:
        return
    for dx in range(BLOCK_WIDTH - 1):
        stdscr.addch(block["y"], block["x"] + dx, ord("#"))


def draw_paddle(stdscr, paddle_x: int, paddle_y: int):
    for dx in range(PADDLE_WIDTH):
        stdscr.addch(paddle_y, paddle_x + dx, ord("="))


def clear_paddle(stdscr, paddle_x: int, paddle_y: int):
    for dx in range(PADDLE_WIDTH):
        stdscr.addch(paddle_y, paddle_x + dx, ord(" "))


def draw_ball(stdscr, ball_x: int, ball_y: int):
    stdscr.addch(ball_y, ball_x, ord("o"))


def clear_ball(stdscr, ball_x: int, ball_y: int):
    stdscr.addch(ball_y, ball_x, ord(" "))


def hit_block(ball_x: int, ball_y: int, blocks):
    for block in blocks:
        if not block["alive"]:
            continue
        within_y = ball_y == block["y"]
        within_x = block["x"] <= ball_x < block["x"] + (BLOCK_WIDTH - 1)
        if within_y and within_x:
            block["alive"] = False
            return True
    return False


def clamp(value: int, min_value: int, max_value: int):
    return max(min_value, min(max_value, value))


def run(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(0)

    h, w = stdscr.getmaxyx()
    min_width = max(70, BLOCK_COLS * BLOCK_WIDTH + SIDE_MARGIN * 2)
    min_height = 24

    if w < min_width or h < min_height:
        stdscr.nodelay(False)
        stdscr.clear()
        stdscr.addstr(1, 2, f"Terminal too small. Need at least {min_width}x{min_height}.")
        stdscr.addstr(3, 2, f"Current size: {w}x{h}")
        stdscr.addstr(5, 2, "Resize terminal and run again. Press any key to exit.")
        stdscr.getch()
        return

    score = 0
    lives = 3

    paddle_y = h - 3
    paddle_x = (w - PADDLE_WIDTH) // 2

    ball_x = w // 2
    ball_y = h // 2
    ball_vx = random.choice([-1, 1])
    ball_vy = BALL_START_SPEED_Y

    blocks = init_blocks(w)
    remaining_blocks = sum(1 for b in blocks if b["alive"])

    last_tick = time.time()

    while True:
        now = time.time()
        dt = now - last_tick
        if dt < FRAME_DELAY:
            time.sleep(FRAME_DELAY - dt)
            continue
        last_tick = time.time()

        key = stdscr.getch()
        if key in (ord("q"), ord("Q")):
            break

        clear_paddle(stdscr, paddle_x, paddle_y)
        clear_ball(stdscr, ball_x, ball_y)

        if key in (curses.KEY_LEFT, ord("a"), ord("A")):
            paddle_x -= PADDLE_SPEED
        elif key in (curses.KEY_RIGHT, ord("d"), ord("D")):
            paddle_x += PADDLE_SPEED

        paddle_x = clamp(paddle_x, 1, w - PADDLE_WIDTH - 1)

        next_x = ball_x + ball_vx
        next_y = ball_y + ball_vy

        if next_x <= 0 or next_x >= w - 1:
            ball_vx *= -1
            next_x = ball_x + ball_vx

        if next_y <= 1:
            ball_vy *= -1
            next_y = ball_y + ball_vy

        if next_y == paddle_y and paddle_x <= next_x < paddle_x + PADDLE_WIDTH:
            relative = next_x - paddle_x
            if relative < PADDLE_WIDTH // 3:
                ball_vx = -1
            elif relative > (PADDLE_WIDTH * 2) // 3:
                ball_vx = 1
            ball_vy = -1
            next_y = ball_y + ball_vy

        if hit_block(next_x, next_y, blocks):
            score += 10
            remaining_blocks -= 1
            ball_vy *= -1
            next_y = ball_y + ball_vy

        if next_y >= h - 1:
            lives -= 1
            if lives <= 0:
                stdscr.clear()
                stdscr.addstr(h // 2 - 1, max(2, w // 2 - 5), "GAME OVER")
                stdscr.addstr(h // 2, max(2, w // 2 - 11), f"Final score: {score}")
                stdscr.addstr(h // 2 + 2, max(2, w // 2 - 17), "Press any key to exit...")
                stdscr.nodelay(False)
                stdscr.getch()
                break
            ball_x = w // 2
            ball_y = h // 2
            ball_vx = random.choice([-1, 1])
            ball_vy = BALL_START_SPEED_Y
            continue

        ball_x, ball_y = next_x, next_y

        stdscr.addstr(0, 2, f"Score: {score}  Lives: {lives}  Blocks: {remaining_blocks}  (A/D or <-/->, Q to quit)")

        for block in blocks:
            if block["alive"]:
                draw_block(stdscr, block)
            else:
                for dx in range(BLOCK_WIDTH - 1):
                    stdscr.addch(block["y"], block["x"] + dx, ord(" "))

        draw_paddle(stdscr, paddle_x, paddle_y)
        draw_ball(stdscr, ball_x, ball_y)

        if remaining_blocks == 0:
            stdscr.clear()
            stdscr.addstr(h // 2 - 1, max(2, w // 2 - 4), "YOU WIN")
            stdscr.addstr(h // 2, max(2, w // 2 - 11), f"Final score: {score}")
            stdscr.addstr(h // 2 + 2, max(2, w // 2 - 17), "Press any key to exit...")
            stdscr.nodelay(False)
            stdscr.getch()
            break

        stdscr.refresh()


def main():
    curses.wrapper(run)


if __name__ == "__main__":
    main()
