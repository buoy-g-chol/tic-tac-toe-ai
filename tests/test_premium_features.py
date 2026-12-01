"""Regression tests for player assignment, statistics, and premium navigation."""

import json
from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from game_logic import (
    assign_symbols,
    available_moves,
    create_board,
    get_winner,
    get_winning_line,
    is_draw,
    make_move,
)
from minimax import choose_ai_move, minimax
from statistics_store import default_statistics, load_statistics, save_statistics


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def run_app(monkeypatch, tmp_path):
    """Run the app with isolated persistent statistics for each UI test."""
    monkeypatch.setenv("TIC_TAC_TOE_STATS_FILE", str(tmp_path / "stats.json"))
    return AppTest.from_file(str(APP_PATH)).run()


def test_starting_player_assigns_symbols_and_keeps_x_first():
    assert assign_symbols("Human") == ("X", "O")
    assert assign_symbols("AI") == ("O", "X")
    with pytest.raises(ValueError):
        assign_symbols("Nobody")


def test_winner_detection_and_winning_line_support_both_symbols():
    for mark in ("X", "O"):
        board = [mark, mark, mark, " ", " ", " ", " ", " ", " "]
        assert get_winner(board) == mark
        assert get_winning_line(board) == (0, 1, 2)


def test_completed_board_rejects_every_later_move():
    won_board = ["X", "X", "X", "O", "O", " ", " ", " ", " "]
    drawn_board = ["X", "O", "X", "X", "O", "O", "O", "X", "X"]
    assert not make_move(won_board, 5, "O")
    assert not make_move(drawn_board, 8, "O")
    assert is_draw(drawn_board)


def test_hard_ai_cannot_lose_with_either_starting_player():
    for starter in ("Human", "AI"):
        human_symbol, ai_symbol = assign_symbols(starter)

        def explore(board, next_mark):
            winner = get_winner(board)
            if winner is not None:
                assert winner != human_symbol
                return
            if is_draw(board):
                return
            if next_mark == ai_symbol:
                move = choose_ai_move(
                    board, "Hard", ai_symbol=ai_symbol, human_symbol=human_symbol
                )
                assert move in available_moves(board)
                child = board.copy()
                child[move] = ai_symbol
                explore(child, human_symbol)
            else:
                for move in available_moves(board):
                    child = board.copy()
                    child[move] = human_symbol
                    explore(child, ai_symbol)

        explore(create_board(), "X")


def test_hard_randomizes_only_between_equally_optimal_moves():
    board = create_board()
    with patch("minimax.random.choice", side_effect=lambda moves: moves[-1]) as picker:
        chosen_move = choose_ai_move(board, "Hard")

    # Every legal opening has utility 0 with perfect responses, so all are optimal.
    assert picker.call_count == 1
    assert picker.call_args.args[0] == available_moves(board)
    assert chosen_move == 8
    assert all(
        minimax(
            ["O" if index == move else cell for index, cell in enumerate(board)],
            False,
        ) == 0
        for move in picker.call_args.args[0]
    )


def test_medium_randomizes_among_equal_scores():
    # A reachable midgame position where squares 6 and 8 have equal estimates.
    board = list("XXOXX O O")
    with patch("minimax.random.choice", side_effect=lambda moves: moves[0]) as picker:
        move = choose_ai_move(board, "Medium")
    assert picker.call_count == 1
    assert len(picker.call_args.args[0]) > 1
    assert move == picker.call_args.args[0][0]


def test_medium_can_be_beaten_through_a_strategic_line():
    board = create_board()
    human_moves = (0, 5, 2, 8)
    medium_tie_choices = iter((4, 6, 1))

    def choose_from_tie(moves):
        move = next(medium_tie_choices)
        assert move in moves  # The selected reply is tied for Medium's best score.
        return move

    with patch("minimax.random.choice", side_effect=choose_from_tie):
        for human_move in human_moves:
            assert make_move(board, human_move, "X")
            if get_winner(board) == "X":
                break
            ai_move = choose_ai_move(board, "Medium")
            assert make_move(board, ai_move, "O")

    assert get_winner(board) == "X"


def test_easy_can_make_a_poor_move_but_stays_legal():
    board = ["O", "O", " ", "X", "X", " ", " ", " ", " "]
    with patch("minimax.random.choice", side_effect=lambda moves: moves[-1]):
        move = choose_ai_move(board, "Easy")
    assert move in available_moves(board)
    assert move != 2  # Easy misses O's immediate winning square in this run.


def test_missing_or_corrupted_statistics_file_is_safe(tmp_path):
    path = tmp_path / "statistics.json"
    assert load_statistics(path) == default_statistics()

    path.write_text("{not valid json", encoding="utf-8")
    assert load_statistics(path) == default_statistics()

    path.write_text('{"human_wins": -1}', encoding="utf-8")
    assert load_statistics(path) == default_statistics()


def test_statistics_persist_only_aggregate_counts(tmp_path):
    path = tmp_path / "statistics.json"
    statistics = {
        "human_wins": 2,
        "ai_wins": 1,
        "draws": 3,
        "games_played": 6,
        "player_name": "must not be saved",
    }
    save_statistics(statistics, path)

    stored = json.loads(path.read_text(encoding="utf-8"))
    assert stored == {
        "human_wins": 2,
        "ai_wins": 1,
        "draws": 3,
        "games_played": 6,
    }
    assert load_statistics(path) == stored


def test_ai_can_open_as_x_and_automatically_take_first_turn(monkeypatch, tmp_path):
    app = run_app(monkeypatch, tmp_path)
    assert not app.exception
    app.button(key="play_now").click().run()
    app.segmented_control(key="selected_starter").set_value("AI").run()
    app.segmented_control(key="selected_difficulty").set_value("Hard").run()
    app.button(key="start_game").click().run()

    assert not app.exception
    assert app.session_state["human_symbol"] == "O"
    assert app.session_state["ai_symbol"] == "X"
    assert app.session_state["board"].count("X") == 1
    assert app.session_state["board"].count("O") == 0
    assert app.session_state["game_over"] is False


def test_human_win_as_o_is_recorded_once_and_persisted(monkeypatch, tmp_path):
    app = run_app(monkeypatch, tmp_path)
    app.session_state["screen"] = "game"
    app.session_state["board"] = ["O", "O", " ", "X", "X", " ", " ", " ", " "]
    app.session_state["game_over"] = False
    app.session_state["ai_pending"] = False
    app.session_state["result_recorded"] = False
    app.session_state["active_starter"] = "AI"
    app.session_state["active_difficulty"] = "Easy"
    app.session_state["human_symbol"] = "O"
    app.session_state["ai_symbol"] = "X"
    app.run()

    app.button(key="cell_2").click().run()
    assert not app.exception
    expected = {"human_wins": 1, "ai_wins": 0, "draws": 0, "games_played": 1}
    assert app.session_state["game_result"] == "human"
    assert app.session_state["winning_line"] == (0, 1, 2)
    assert app.session_state["statistics"] == expected
    assert app.button(key="cell_5").disabled

    app.run()
    assert app.session_state["statistics"] == expected
    assert json.loads((tmp_path / "stats.json").read_text(encoding="utf-8")) == expected


def test_ai_win_as_x_is_recorded_by_player_identity(monkeypatch, tmp_path):
    app = run_app(monkeypatch, tmp_path)
    app.session_state["screen"] = "game"
    app.session_state["board"] = ["X", "X", " ", "O", "O", " ", " ", " ", " "]
    app.session_state["game_over"] = False
    app.session_state["ai_pending"] = True
    app.session_state["result_recorded"] = False
    app.session_state["active_starter"] = "AI"
    app.session_state["active_difficulty"] = "Hard"
    app.session_state["human_symbol"] = "O"
    app.session_state["ai_symbol"] = "X"
    app.run()

    assert not app.exception
    assert app.session_state["game_result"] == "ai"
    assert app.session_state["winning_line"] == (0, 1, 2)
    assert app.session_state["statistics"] == {
        "human_wins": 0,
        "ai_wins": 1,
        "draws": 0,
        "games_played": 1,
    }


def test_reset_statistics_requires_confirmation(monkeypatch, tmp_path):
    app = run_app(monkeypatch, tmp_path)
    app.session_state["statistics"] = {
        "human_wins": 2,
        "ai_wins": 1,
        "draws": 1,
        "games_played": 4,
    }
    app.run()
    assert app.button(key="reset_statistics").disabled

    app.checkbox(key="reset_confirmation").check().run()
    app.button(key="reset_statistics").click().run()
    assert not app.exception
    assert app.session_state["statistics"] == default_statistics()
    assert json.loads((tmp_path / "stats.json").read_text(encoding="utf-8")) == default_statistics()


def test_change_settings_starts_new_match_without_erasing_statistics(monkeypatch, tmp_path):
    app = run_app(monkeypatch, tmp_path)
    app.session_state["screen"] = "game"
    app.session_state["board"] = ["X", "O", " ", " ", " ", " ", " ", " ", " "]
    app.session_state["game_over"] = True
    app.session_state["ai_pending"] = False
    app.session_state["result_recorded"] = True
    app.session_state["game_result"] = "draw"
    app.session_state["statistics"] = {
        "human_wins": 1,
        "ai_wins": 2,
        "draws": 1,
        "games_played": 4,
    }
    app.run()

    app.button(key="change_settings").click().run()
    assert app.session_state["screen"] == "setup"
    assert app.session_state["board"] == ["X", "O", " ", " ", " ", " ", " ", " ", " "]

    app.segmented_control(key="selected_starter").set_value("AI").run()
    app.segmented_control(key="selected_difficulty").set_value("Easy").run()
    app.button(key="start_game").click().run()

    assert not app.exception
    assert app.session_state["active_starter"] == "AI"
    assert app.session_state["active_difficulty"] == "Easy"
    assert app.session_state["board"].count("X") == 1
    assert app.session_state["statistics"] == {
        "human_wins": 1,
        "ai_wins": 2,
        "draws": 1,
        "games_played": 4,
    }


def test_historical_percentages_use_completed_results(monkeypatch, tmp_path):
    app = run_app(monkeypatch, tmp_path)
    app.session_state["statistics"] = {
        "human_wins": 2,
        "ai_wins": 1,
        "draws": 1,
        "games_played": 4,
    }
    app.run()
    captions = [caption.value for caption in app.caption]
    assert "50.0% historical" in captions
    assert captions.count("25.0% historical") == 2
