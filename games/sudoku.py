# ==============================================================
#  SUDOKU : generator and solver
# ==============================================================
"""Sudoku generator and solver using backtracking. A grid is a list of 81 ints (0 = empty)."""

import random


def can_place(grid, i, n):
    row, col = divmod(i, 9)
    top, left = row // 3 * 3, col // 3 * 3
    return (
        n not in grid[row * 9 : row * 9 + 9]
        and n not in grid[col::9]
        and all(
            grid[r * 9 + c] != n
            for r in range(top, top + 3)
            for c in range(left, left + 3)
        )
    )


def options(grid, i):
    return [n for n in range(1, 10) if can_place(grid, i, n)]


def next_cell(grid):
    """Pick the empty cell with the fewest choices (much faster than left to right)."""
    empty = [i for i in range(81) if grid[i] == 0]
    return min(empty, key=lambda i: len(options(grid, i))) if empty else None


def fill(grid):
    """Fill an empty grid with a random valid solution."""
    i = next_cell(grid)
    if i is None:
        return True
    for n in random.sample(options(grid, i), len(options(grid, i))):
        grid[i] = n
        if fill(grid):
            return True
    grid[i] = 0
    return False


def count_solutions(grid, limit=2):
    i = next_cell(grid)
    if i is None:
        return 1
    total = 0
    for n in options(grid, i):
        grid[i] = n
        total += count_solutions(grid, limit - total)
        grid[i] = 0
        if total >= limit:
            break
    return total


def generate(level="easy"):
    """Return (puzzle, solution). Cells are removed only while the answer stays unique."""
    solution = [0] * 81
    fill(solution)
    puzzle = solution[:]
    to_remove = 35 if level == "easy" else 48
    for i in random.sample(range(81), 81):
        if to_remove == 0:
            break
        saved, puzzle[i] = puzzle[i], 0
        if count_solutions(puzzle[:]) == 1:
            to_remove -= 1
        else:
            puzzle[i] = saved
    return puzzle, solution
