# ==============================================================
#  TESTS : automatic checks for every game
# ==============================================================
import random
import unittest
import chess
from games import tictactoe, chess_ai, sudoku, hangman, connect4, material


class GameTests(unittest.TestCase):
    def test_tictactoe_hard_ai_never_loses(self):
        for _ in range(100):
            board = [" "] * 9
            while not tictactoe.winner(board):
                board[random.choice([i for i in range(9) if board[i] == " "])] = "X"
                if not tictactoe.winner(board):
                    board[tictactoe.ai_move(board, "hard")] = "O"
            self.assertNotEqual(tictactoe.winner(board), "X")

    def test_chess_ai_finds_mate_in_one(self):
        board = chess.Board("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1")
        board.push(chess_ai.best_move(board, "hard"))
        self.assertTrue(board.is_checkmate())

    def test_chess_ai_takes_free_queen(self):
        board = chess.Board("4k3/8/8/3q4/8/8/8/3RK3 w - - 0 1")
        self.assertEqual(chess_ai.best_move(board, "hard").uci(), "d1d5")

    def test_captured_pieces_and_lead(self):
        board = chess.Board()
        for move in ("e4", "d5", "exd5", "Qxd5", "Nc3", "Qxg2"):
            board.push_san(move)
        taken = material.captured(board)
        self.assertEqual(taken[chess.WHITE], [chess.PAWN])
        self.assertEqual(taken[chess.BLACK], [chess.PAWN, chess.PAWN])
        self.assertEqual(material.advantage(board, chess.BLACK), 1)

    def test_sudoku_has_one_solution(self):
        for level in ("easy", "hard"):
            puzzle, solution = sudoku.generate(level)
            self.assertEqual(sudoku.count_solutions(puzzle[:]), 1)
            self.assertTrue(all(p in (0, s) for p, s in zip(puzzle, solution)))

    def test_word_file(self):
        words = hangman.load_words()
        self.assertIn(("sonic", "movie"), words)
        self.assertEqual(len(words), len({w for w, _ in words}))

    def test_hangman(self):
        self.assertIsNone(hangman.clean("a1"))
        self.assertTrue(hangman.solved("code", set("code")))

    # ----------------------------------------------------------
    #  CONNECT FOUR
    # ----------------------------------------------------------
    def test_connect4_pieces_fall_to_the_bottom(self):
        board = connect4.new_board()
        self.assertEqual(connect4.drop(board, 3, "X"), 5 * 7 + 3)  # bottom row
        self.assertEqual(connect4.drop(board, 3, "O"), 4 * 7 + 3)  # sits on top of it
        for _ in range(4):
            connect4.drop(board, 3, "X")
        self.assertIsNone(connect4.drop(board, 3, "X"))  # column is full

    def test_connect4_detects_all_four_directions(self):
        def after(moves):  # moves: list of (column, piece)
            board = connect4.new_board()
            for col, piece in moves:
                connect4.drop(board, col, piece)
            return connect4.winner(board)

        self.assertEqual(after([(c, "X") for c in range(4)]), "X")  # horizontal
        self.assertEqual(after([(0, "O")] * 4), "O")  # vertical
        diagonal = [
            (0, "X"),
            (1, "O"),
            (1, "X"),
            (2, "O"),
            (2, "O"),
            (2, "X"),
            (3, "O"),
            (3, "O"),
            (3, "O"),
            (3, "X"),
        ]
        self.assertEqual(after(diagonal), "X")  # diagonal /
        mirrored = [
            (3, "X"),
            (2, "O"),
            (2, "X"),
            (1, "O"),
            (1, "O"),
            (1, "X"),
            (0, "O"),
            (0, "O"),
            (0, "O"),
            (0, "X"),
        ]
        self.assertEqual(after(mirrored), "X")  # diagonal \

    def test_connect4_ai_wins_and_blocks(self):
        board = connect4.new_board()
        for col in (0, 1, 2):  # O has three in a row on the bottom: play the winner
            connect4.drop(board, col, "O")
        for col in (4, 4, 5):
            connect4.drop(board, col, "X")
        self.assertEqual(connect4.ai_move(board, "hard"), 3)
        board = connect4.new_board()
        for col in (0, 1, 2):  # X threatens to win: the computer must block
            connect4.drop(board, col, "X")
        self.assertEqual(connect4.ai_move(board, "easy"), 3)

    def test_connect4_pruning_does_not_change_the_result(self):
        def plain(board, depth, piece):  # minimax with NO pruning
            moves = connect4.legal_columns(board)
            if not moves:
                return 0
            if depth == 0:
                return connect4.evaluate(board, piece)
            other = "O" if piece == "X" else "X"
            best = -connect4.INFINITY
            for col in moves:
                cell = connect4.drop(board, col, piece)
                if connect4.wins_at(board, cell):
                    score = connect4.WIN + depth
                else:
                    score = -plain(board, depth - 1, other)
                connect4.undo(board, col)
                best = max(best, score)
            return best

        board = connect4.new_board()
        for col in (3, 3, 2, 4):
            connect4.drop(board, col, "X" if col in (3, 2) else "O")
        with_pruning = connect4.negamax(
            board, 4, -connect4.INFINITY, connect4.INFINITY, "X"
        )
        self.assertEqual(with_pruning, plain(board, 4, "X"))

    def test_connect4_hard_ai_never_loses_to_random_play(self):
        for _ in range(5):
            board = connect4.new_board()
            while not connect4.winner(board):
                connect4.drop(board, random.choice(connect4.legal_columns(board)), "X")
                if not connect4.winner(board):
                    connect4.drop(board, connect4.ai_move(board, "hard"), "O")
            self.assertNotEqual(connect4.winner(board), "X")


if __name__ == "__main__":
    unittest.main()
