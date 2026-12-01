"""From-scratch Minimax players for the two human-versus-AI symbols."""

import random

from game_logic import EMPTY, WINNING_LINES, available_moves, get_winner, is_game_over


def _estimate_board(board, ai_symbol, human_symbol):
    """Estimate an unfinished board from the AI player's perspective.

    Each still-open line is a small positive opportunity for the AI or a small
    negative risk from the human. This estimate is used only by Medium mode;
    Hard mode searches until it can use exact terminal utilities.
    """
    estimate = 0.0
    for line in WINNING_LINES:
        marks = [board[position] for position in line]
        if human_symbol not in marks:
            estimate += 0.1
        elif ai_symbol not in marks:
            estimate -= 0.1
    return estimate


def minimax(board, is_ai_turn, depth=None, ai_symbol="O", human_symbol="X"):
    """Return the board score with AI maximizing and the human minimizing.

    Terminal utilities are +1 for an AI win, -1 for a human win, and 0 for a
    draw. If ``depth`` is supplied, the search stops at that many plies and
    uses a simple position estimate. The board is copied before each move.
    """
    winner = get_winner(board)
    if winner == ai_symbol:
        return 1
    if winner == human_symbol:
        return -1
    if is_game_over(board):
        return 0
    if depth == 0:
        return _estimate_board(board, ai_symbol, human_symbol)

    player = ai_symbol if is_ai_turn else human_symbol
    next_turn_is_ai = not is_ai_turn
    next_depth = None if depth is None else depth - 1

    if is_ai_turn:
        best_score = -float("inf")
        for position in available_moves(board):
            next_board = board.copy()
            next_board[position] = player
            score = minimax(next_board, next_turn_is_ai, next_depth, ai_symbol, human_symbol)
            best_score = max(best_score, score)
        return best_score

    best_score = float("inf")
    for position in available_moves(board):
        next_board = board.copy()
        next_board[position] = player
        score = minimax(next_board, next_turn_is_ai, next_depth, ai_symbol, human_symbol)
        best_score = min(best_score, score)
    return best_score


def choose_ai_move(
    board,
    difficulty="Hard",
    medium_depth=2,
    ai_symbol="O",
    human_symbol="X",
):
    """Return a legal AI move, breaking equal-score ties at random.

    Easy chooses from all legal cells. Medium uses a depth-limited search with
    a position estimate. Hard searches every continuation and randomizes only
    among moves with the same optimal Minimax score.
    """
    if ai_symbol not in ("X", "O") or human_symbol not in ("X", "O") or ai_symbol == human_symbol:
        raise ValueError("ai_symbol and human_symbol must be different marks: 'X' and 'O'")
    if difficulty not in ("Easy", "Medium", "Hard"):
        raise ValueError("difficulty must be 'Easy', 'Medium', or 'Hard'")
    if is_game_over(board):
        return None

    moves = available_moves(board)
    if not moves:
        return None
    if difficulty == "Easy":
        return random.choice(moves)

    search_depth = medium_depth if difficulty == "Medium" else None
    scored_moves = []
    for position in moves:
        candidate = board.copy()
        candidate[position] = ai_symbol
        # The chosen move consumes one ply before Minimax starts its recursion.
        remaining_depth = None if search_depth is None else max(0, search_depth - 1)
        score = minimax(candidate, False, remaining_depth, ai_symbol, human_symbol)
        scored_moves.append((position, score))

    best_score = max(score for _, score in scored_moves)
    best_moves = [position for position, score in scored_moves if score == best_score]
    return random.choice(best_moves)
