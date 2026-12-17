# ==============================================================
#  CHESS : computer player
# ==============================================================
"""Chess AI: negamax (a compact form of minimax) with alpha-beta pruning.
The python-chess library handles the rules; the thinking is done here."""

import random
import chess

VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}
CENTER = [chess.D4, chess.E4, chess.D5, chess.E5]
MATE = 100000


def evaluate(board):
    """Score from the point of view of the side to move."""
    score = 0
    for square, piece in board.piece_map().items():
        value = VALUES[piece.piece_type]
        if square in CENTER:
            value += 20
        if piece.piece_type in (chess.KNIGHT, chess.BISHOP) and chess.square_rank(
            square
        ) not in (0, 7):
            value += 15  # reward developing pieces
        score += value if piece.color == board.turn else -value
    return score


def ordered(board, moves):
    """Look at captures first, so pruning cuts more branches."""
    return sorted(moves, key=board.is_capture, reverse=True)


def quiesce(board, alpha, beta):
    """Finish capture sequences, so the AI does not stop mid-exchange."""
    best = evaluate(board)
    if best >= beta:
        return best
    alpha = max(alpha, best)
    for move in list(board.generate_legal_captures()):
        board.push(move)
        score = -quiesce(board, -beta, -alpha)
        board.pop()
        best = max(best, score)
        alpha = max(alpha, score)
        if alpha >= beta:
            break
    return best


def negamax(board, depth, alpha, beta):
    if board.is_checkmate():
        return -MATE - depth  # prefer the quickest mate
    if board.is_stalemate() or board.is_insufficient_material():
        return 0
    if depth == 0:
        return quiesce(board, alpha, beta)
    best = -MATE * 2
    for move in ordered(board, board.legal_moves):
        board.push(move)
        score = -negamax(board, depth - 1, -beta, -alpha)
        board.pop()
        best = max(best, score)
        alpha = max(alpha, score)
        if alpha >= beta:
            break
    return best


def best_move(board, level):
    depth = 1 if level == "easy" else 3
    moves = list(board.legal_moves)
    random.shuffle(moves)  # variety between equal moves
    best, choice = -MATE * 2, None
    for move in ordered(board, moves):
        board.push(move)
        score = -negamax(board, depth - 1, -MATE * 2, -best)
        board.pop()
        if score > best:
            best, choice = score, move
    return choice
