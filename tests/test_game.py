"""Automated tests for game rules and Minimax decisions (run with unittest)."""

import unittest

from game_logic import create_board, get_winner, is_draw, make_move
from minimax import choose_ai_move, minimax


class GameLogicTests(unittest.TestCase):
    def test_winner_detection_all_directions(self):
        for line in ((0, 1, 2), (0, 3, 6), (0, 4, 8), (2, 4, 6)):
            board = create_board()
            for position in line:
                board[position] = "X"
            self.assertEqual(get_winner(board), "X")

    def test_move_validation(self):
        board = create_board()
        self.assertTrue(make_move(board, 0, "X"))
        self.assertFalse(make_move(board, 0, "O"))
        self.assertFalse(make_move(board, 9, "O"))
        self.assertFalse(make_move(board, 1, "Y"))

    def test_draw_detection(self):
        board = ["X", "O", "X", "X", "O", "O", "O", "X", "X"]
        self.assertTrue(is_draw(board))

    def test_human_can_win_against_a_deliberately_weak_ai(self):
        # Weak O repeatedly plays a corner instead of blocking X's top row.
        board = create_board()
        for position, player in ((0, "X"), (4, "O"), (1, "X"), (8, "O"), (2, "X")):
            self.assertTrue(make_move(board, position, player))
        self.assertEqual(get_winner(board), "X")


class MinimaxTests(unittest.TestCase):
    def test_takes_immediate_win(self):
        board = ["O", "O", " ", "X", "X", " ", " ", " ", " "]
        self.assertEqual(choose_ai_move(board), 2)

    def test_blocks_immediate_human_win(self):
        board = ["X", "X", " ", "O", " ", " ", " ", "O", " "]
        self.assertEqual(choose_ai_move(board), 2)

    def test_returns_only_valid_empty_move(self):
        board = ["X", "O", "X", " ", "X", "O", "O", "X", " "]
        move = choose_ai_move(board)
        self.assertIn(move, (3, 8))
        self.assertEqual(board[move], " ")
        self.assertIsNone(choose_ai_move(["X", "O", "X", "X", "O", "O", "O", "X", "X"]))

    def test_terminal_utilities(self):
        self.assertEqual(minimax(["O", "O", "O", "X", "X", " ", " ", " ", " "], False), 1)
        self.assertEqual(minimax(["X", "X", "X", "O", "O", " ", " ", " ", " "], True), -1)
        self.assertEqual(minimax(["X", "O", "X", "X", "O", "O", "O", "X", "X"], True), 0)

    def test_optimal_human_can_hold_ai_to_a_draw(self):
        """A human who always chooses the lowest-scoring continuation draws."""
        def play(board, ai_turn):
            if get_winner(board) == "O":
                return 1
            if get_winner(board) == "X":
                return -1
            if " " not in board:
                return 0
            if ai_turn:
                move = choose_ai_move(board)
                child = board.copy()
                child[move] = "O"
                return play(child, False)
            # Simulate a human who understands Minimax and minimizes O's score.
            return min(
                play(["X" if i == move else cell for i, cell in enumerate(board)], True)
                for move, cell in enumerate(board) if cell == " "
            )

        self.assertEqual(play(create_board(), False), 0)

    def test_ai_cannot_lose_from_any_reachable_state(self):
        """Exhaustively walk legal game states where AI plays the selected move."""
        def visit(board, next_player):
            winner = get_winner(board)
            if winner is not None or " " not in board:
                self.assertNotEqual(winner, "X", "AI allowed a human win")
                return
            if next_player == "O":
                move = choose_ai_move(board)
                self.assertIsNotNone(move)
                self.assertEqual(board[move], " ")
                child = board.copy()
                child[move] = "O"
                visit(child, "X")
            else:
                for move in range(9):
                    if board[move] == " ":
                        child = board.copy()
                        child[move] = "X"
                        visit(child, "O")
        visit(create_board(), "X")


if __name__ == "__main__":
    unittest.main()
