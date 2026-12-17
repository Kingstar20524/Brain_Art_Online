# ==============================================================
#  CONNECT FOUR : rules and computer player
# ==============================================================
"""Connect Four rules and AI (negamax with alpha-beta pruning).

The board is a flat list of 42 cells.  Row 0 is the TOP row and column 0 is
the LEFT column, so the cell at (row, col) is board[row * 7 + col].
"X" is the first player, "O" is the second player and " " is an empty cell.
"""

import random

# --------------------------------------------------------------
#  CONSTANTS
# --------------------------------------------------------------
ROWS = 6
COLS = 7
EMPTY = " "
WIN = 100000  # score of a winning move
INFINITY = 10**9
COLUMN_ORDER = [3, 2, 4, 1, 5, 0, 6]  # centre first: pruning works better
DEPTH = {"easy": 2, "hard": 6}  # how many moves the computer looks ahead


# --------------------------------------------------------------
#  LINES OF FOUR (worked out once, when the file is loaded)
# --------------------------------------------------------------
def _all_lines():
    """Every group of four cells in a straight line (69 groups)."""
    lines = []
    for row in range(ROWS):
        for col in range(COLS):
            # right, down, down-right, down-left
            for d_row, d_col in ((0, 1), (1, 0), (1, 1), (1, -1)):
                end_row, end_col = row + 3 * d_row, col + 3 * d_col
                if 0 <= end_row < ROWS and 0 <= end_col < COLS:
                    lines.append(
                        tuple(
                            (row + i * d_row) * COLS + (col + i * d_col)
                            for i in range(4)
                        )
                    )
    return lines


LINES = _all_lines()
# For each cell: only the lines that pass through it (makes win checks fast)
LINES_THROUGH = [
    [line for line in LINES if cell in line] for cell in range(ROWS * COLS)
]


# --------------------------------------------------------------
#  BOARD HELPERS
# --------------------------------------------------------------
def new_board():
    return [EMPTY] * (ROWS * COLS)


def legal_columns(board):
    """Columns that are not full (a column is full when its top cell is used)."""
    return [col for col in range(COLS) if board[col] == EMPTY]


def drop(board, col, piece):
    """Drop a piece into a column. Returns the cell it lands on, or None if full."""
    for row in range(ROWS - 1, -1, -1):  # start at the bottom
        cell = row * COLS + col
        if board[cell] == EMPTY:
            board[cell] = piece
            return cell
    return None


def undo(board, col):
    """Take back the top piece of a column (used by the computer while thinking)."""
    for row in range(ROWS):
        cell = row * COLS + col
        if board[cell] != EMPTY:
            board[cell] = EMPTY
            return


# --------------------------------------------------------------
#  WINNING
# --------------------------------------------------------------
def wins_at(board, cell):
    """True if the piece on this cell is part of four in a row."""
    piece = board[cell]
    return any(all(board[i] == piece for i in line) for line in LINES_THROUGH[cell])


def winning_line(board):
    """The four winning cells, or None if nobody has won yet."""
    for line in LINES:
        first = board[line[0]]
        if first != EMPTY and all(board[i] == first for i in line):
            return line
    return None


def winner(board):
    """Return 'X', 'O', 'draw' or None (still running)."""
    line = winning_line(board)
    if line:
        return board[line[0]]
    return None if legal_columns(board) else "draw"


# --------------------------------------------------------------
#  COMPUTER PLAYER
# --------------------------------------------------------------
def evaluate(board, piece):
    """Score a position for `piece`. Higher is better for `piece`.

    Every group of four cells is looked at: groups with 3 of our pieces and an
    empty cell are valuable, groups with 3 of the opponent's pieces are dangerous.
    Pieces in the centre column are worth more because they join more groups.
    """
    other = "O" if piece == "X" else "X"
    score = 3 * sum(1 for row in range(ROWS) if board[row * COLS + COLS // 2] == piece)
    for line in LINES:
        cells = [board[i] for i in line]
        mine, theirs = cells.count(piece), cells.count(other)
        if theirs == 0:
            score += (0, 1, 5, 50, 0)[mine]
        elif mine == 0:
            score -= (0, 1, 5, 60, 0)[theirs]
    return score


def negamax(board, depth, alpha, beta, piece):
    """Score the position for `piece`, who is about to move.

    Negamax is minimax written in a shorter way: what is good for one player
    is equally bad for the other, so the score is simply negated at each level.
    Alpha-beta pruning stops searching a branch once it cannot change the result.
    """
    moves = [col for col in COLUMN_ORDER if board[col] == EMPTY]
    if not moves:
        return 0  # board full: draw
    if depth == 0:
        return evaluate(board, piece)
    other = "O" if piece == "X" else "X"
    best = -INFINITY
    for col in moves:
        cell = drop(board, col, piece)
        if wins_at(board, cell):
            score = WIN + depth  # a quicker win is better
        else:
            score = -negamax(board, depth - 1, -beta, -alpha, other)
        undo(board, col)
        best = max(best, score)
        alpha = max(alpha, score)
        if alpha >= beta:  # pruning: the opponent will avoid this branch
            break
    return best


def ai_move(board, level, piece="O"):
    """Choose a column for the computer."""
    depth = DEPTH[level]
    other = "O" if piece == "X" else "X"
    best_score, best_col = -INFINITY - 1, None
    for col in COLUMN_ORDER:
        if board[col] != EMPTY:
            continue
        cell = drop(board, col, piece)
        if wins_at(board, cell):
            score = WIN + depth
        else:
            score = -negamax(board, depth - 1, -INFINITY, INFINITY, other)
        undo(board, col)
        if score > best_score:
            best_score, best_col = score, col
    return best_col
