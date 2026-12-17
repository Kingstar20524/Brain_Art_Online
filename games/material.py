# ==============================================================
#  CHESS : captured pieces and score
# ==============================================================
"""Which pieces each side has taken, and who is ahead on material."""

import chess

POINTS = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
    chess.KING: 0,
}


def captured(board):
    """Replay the game and return {colour: [piece types that colour has taken]}."""
    taken = {chess.WHITE: [], chess.BLACK: []}
    replay = board.root()
    for move in board.move_stack:
        if replay.is_capture(move):
            # en passant: the taken pawn is not on the destination square
            victim = (
                chess.PAWN
                if replay.is_en_passant(move)
                else replay.piece_type_at(move.to_square)
            )
            taken[replay.turn].append(victim)
        replay.push(move)
    for pieces in taken.values():
        pieces.sort(key=lambda p: (POINTS[p], p))
    return taken


def advantage(board, colour):
    """Points of material `colour` is ahead by (negative if behind). Counts promotions too."""
    return sum(
        POINTS[p.piece_type] * (1 if p.color == colour else -1)
        for p in board.piece_map().values()
    )
