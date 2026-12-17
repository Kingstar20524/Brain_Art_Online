# ==============================================================
#  TIC-TAC-TOE : rules and computer player
# ==============================================================
"""Tic-tac-toe rules and AI (minimax with alpha-beta pruning)."""

import random

WINS = [
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
]


def winner(board):
    """Return 'X', 'O', 'draw' or None (still running)."""
    for a, b, c in WINS:
        if board[a] != " " and board[a] == board[b] == board[c]:
            return board[a]
    return None if " " in board else "draw"


def minimax(board, is_ai, alpha=-100, beta=100, depth=0):
    result = winner(board)
    if result:
        return {"O": 10 - depth, "X": depth - 10, "draw": 0}[result]
    best = -100 if is_ai else 100
    for i in range(9):
        if board[i] != " ":
            continue
        board[i] = "O" if is_ai else "X"
        score = minimax(board, not is_ai, alpha, beta, depth + 1)
        board[i] = " "
        if is_ai:
            best, alpha = max(best, score), max(alpha, score)
        else:
            best, beta = min(best, score), min(beta, score)
        if beta <= alpha:  # pruning: the other side will avoid this branch
            break
    return best


def ai_move(board, level):
    free = [i for i in range(9) if board[i] == " "]
    if level == "easy":
        return random.choice(free)

    def score(i):
        board[i] = "O"
        value = minimax(board, False)
        board[i] = " "
        return value

    return max(free, key=score)
