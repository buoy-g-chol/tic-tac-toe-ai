"""Tests for Easy, Medium, and Hard AI levels."""

from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from game_logic import available_moves, create_board
from minimax import choose_ai_move


def test_easy_chooses_randomly_from_legal_moves_without_changing_board():
    board = ["X", "O", "X", " ", "X", "O", "O", "X", " "]
    original_board = board.copy()
    legal_moves = available_moves(board)

    with patch("minimax.random.choice", side_effect=lambda moves: moves[-1]) as choose:
        move = choose_ai_move(board, "Easy")

    choose.assert_called_once_with(legal_moves)
    assert move in legal_moves
    assert board == original_board


def test_medium_takes_immediate_win():
    board = ["O", "O", " ", "X", "X", " ", " ", " ", " "]
    assert choose_ai_move(board, "Medium") == 2


def test_medium_blocks_immediate_human_win():
    board = ["X", "X", " ", "O", " ", " ", " ", "O", " "]
    assert choose_ai_move(board, "Medium") == 2


def test_hard_takes_win_and_blocks_threat():
    winning_board = ["O", "O", " ", "X", "X", " ", " ", " ", " "]
    blocking_board = ["X", "X", " ", "O", " ", " ", " ", "O", " "]
    assert choose_ai_move(winning_board, "Hard") == 2
    assert choose_ai_move(blocking_board, "Hard") == 2


@pytest.mark.parametrize("difficulty", ["Easy", "Medium", "Hard"])
def test_every_difficulty_returns_a_legal_move(difficulty):
    board = create_board()
    move = choose_ai_move(board, difficulty)
    assert move in available_moves(board)


def test_difficulty_selection_applies_on_new_game_and_keeps_scoreboard(monkeypatch, tmp_path):
    monkeypatch.setenv("TIC_TAC_TOE_STATS_FILE", str(tmp_path / "stats.json"))
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path)).run()
    assert not app.exception

    app.session_state["statistics"] = {
        "human_wins": 2,
        "ai_wins": 1,
        "draws": 3,
        "games_played": 6,
    }
    app.button(key="play_now").click().run()
    app.segmented_control(key="selected_difficulty").set_value("Medium").run()
    app.button(key="start_game").click().run()

    assert not app.exception
    assert app.session_state["active_difficulty"] == "Medium"
    assert app.session_state["board"] == create_board()
    assert app.session_state["statistics"] == {
        "human_wins": 2,
        "ai_wins": 1,
        "draws": 3,
        "games_played": 6,
    }
