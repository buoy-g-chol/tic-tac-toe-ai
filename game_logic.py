"""Rules and board helpers for Tic-Tac-Toe.

The board is a list of nine cells, numbered 0 through 8 from left to right,
top to bottom. An empty cell contains a single space.
"""

EMPTY = " "
BOARD_SIZE = 9
WINNING_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # columns
    (0, 4, 8), (2, 4, 6),             # diagonals
)


def create_board():
    """Return a new, empty 3x3 board represented as a list of nine cells."""
    return [EMPTY] * BOARD_SIZE


def available_moves(board):
    """Return the indexes of all unoccupied cells."""
    return [index for index, cell in enumerate(board) if cell == EMPTY]


def make_move(board, position, player):
    """Place X or O in an empty cell, unless the game has already ended."""
    if player not in ("X", "O") or not isinstance(position, int) or isinstance(position, bool):
        return False
    if position not in range(BOARD_SIZE) or board[position] != EMPTY or is_game_over(board):
        return False
    board[position] = player
    return True


def get_winning_line(board):
    """Return the indexes in the winning line, or None if there is no winner."""
    for a, b, c in WINNING_LINES:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return (a, b, c)
    return None


def get_winner(board):
    """Return the winning mark, or None when no player has won."""
    line = get_winning_line(board)
    return board[line[0]] if line is not None else None


def assign_symbols(starting_player):
    """Return (human mark, AI mark), with X always taking the first turn."""
    if starting_player == "Human":
        return "X", "O"
    if starting_player == "AI":
        return "O", "X"
    raise ValueError("starting_player must be 'Human' or 'AI'")


def is_draw(board):
    """Return True when every cell is full and there is no winner."""
    return get_winner(board) is None and EMPTY not in board


def is_game_over(board):
    """Return True if the board has a winner or is a draw."""
    return get_winner(board) is not None or is_draw(board)
