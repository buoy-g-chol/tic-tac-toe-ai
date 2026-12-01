"""Streamlit interface for the Tic-Tac-Toe Minimax project."""

import streamlit as st

from game_logic import (
    assign_symbols,
    create_board,
    get_winner,
    get_winning_line,
    is_draw,
    make_move,
)
from minimax import choose_ai_move
from statistics_store import default_statistics, load_statistics, save_statistics


st.set_page_config(
    page_title="Tic-Tac-Toe AI",
    page_icon=":material/grid_3x3:",
    layout="centered",
    initial_sidebar_state="collapsed",
)


def initialize_state():
    """Initialize each browser session once; persisted scores load from JSON."""
    defaults = {
        "screen": "home",
        "board": create_board(),
        "game_over": False,
        "ai_pending": False,
        "result_recorded": False,
        "game_result": None,
        "winning_line": None,
        "active_starter": "Human",
        "selected_starter": "Human",
        "active_difficulty": "Hard",
        "selected_difficulty": "Hard",
        "human_symbol": "X",
        "ai_symbol": "O",
        "last_move_by": None,
        "reset_confirmation": False,
        "statistics_save_error": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if "statistics" not in st.session_state:
        st.session_state.statistics = load_statistics()


def begin_round(starter, difficulty):
    """Start a clean board with the chosen settings; keep historical statistics."""
    human_symbol, ai_symbol = assign_symbols(starter)
    st.session_state.screen = "game"
    st.session_state.board = create_board()
    st.session_state.game_over = False
    st.session_state.ai_pending = ai_symbol == "X"  # X always takes the first move.
    st.session_state.result_recorded = False
    st.session_state.game_result = None
    st.session_state.winning_line = None
    st.session_state.active_starter = starter
    st.session_state.active_difficulty = difficulty
    st.session_state.human_symbol = human_symbol
    st.session_state.ai_symbol = ai_symbol
    st.session_state.last_move_by = None
    st.session_state.statistics_save_error = False


def start_selected_game():
    begin_round(st.session_state.selected_starter, st.session_state.selected_difficulty)


def play_again():
    begin_round(st.session_state.active_starter, st.session_state.active_difficulty)


def open_setup():
    st.session_state.screen = "setup"


def return_home():
    st.session_state.screen = "home"


def change_settings():
    # Setup widgets remain intact, and leaving a completed game never touches scores.
    st.session_state.screen = "setup"


def record_result(result):
    """Record one completed result exactly once and persist aggregate counts."""
    if st.session_state.game_over or st.session_state.result_recorded:
        return

    st.session_state.game_over = True
    st.session_state.game_result = result
    st.session_state.winning_line = get_winning_line(st.session_state.board)
    st.session_state.result_recorded = True

    statistics = dict(st.session_state.statistics)
    key = {"human": "human_wins", "ai": "ai_wins", "draw": "draws"}[result]
    statistics[key] += 1
    statistics["games_played"] += 1
    st.session_state.statistics = statistics
    try:
        save_statistics(statistics)
        st.session_state.statistics_save_error = False
    except OSError:
        # Keep this session playable even if the local disk is read-only or full.
        st.session_state.statistics_save_error = True


def finish_if_needed():
    """Set the result from the board without assuming a particular mark wins."""
    winner = get_winner(st.session_state.board)
    if winner == st.session_state.ai_symbol:
        record_result("ai")
    elif winner == st.session_state.human_symbol:
        record_result("human")
    elif is_draw(st.session_state.board):
        record_result("draw")


def play_human_move(position):
    """Apply a human move and schedule the automatic AI response."""
    if (
        st.session_state.screen != "game"
        or st.session_state.game_over
        or st.session_state.ai_pending
    ):
        return
    if not make_move(st.session_state.board, position, st.session_state.human_symbol):
        return

    finish_if_needed()
    if not st.session_state.game_over:
        st.session_state.last_move_by = "human"
        st.session_state.ai_pending = True


def make_ai_move():
    """Run the selected AI automatically, showing a small native spinner."""
    if not st.session_state.ai_pending or st.session_state.game_over:
        return
    with st.spinner("AI is thinking…", show_time=False):
        position = choose_ai_move(
            st.session_state.board,
            st.session_state.active_difficulty,
            ai_symbol=st.session_state.ai_symbol,
            human_symbol=st.session_state.human_symbol,
        )
        if position is not None:
            make_move(st.session_state.board, position, st.session_state.ai_symbol)
            st.session_state.last_move_by = "ai"
        st.session_state.ai_pending = False
    finish_if_needed()


def reset_statistics():
    """Persist zero scores after the checkbox has explicitly confirmed intent."""
    if not st.session_state.reset_confirmation:
        return
    statistics = default_statistics()
    st.session_state.statistics = statistics
    try:
        save_statistics(statistics)
        st.session_state.statistics_save_error = False
    except OSError:
        st.session_state.statistics_save_error = True
    st.session_state.reset_confirmation = False


def current_theme():
    """Read the active Light or Dark appearance selected in Streamlit settings."""
    try:
        return st.context.theme.type
    except (AttributeError, TypeError):
        return "light"


def render_styles():
    """Add the game's responsive board and theme-aware visual styling."""
    dark = current_theme() == "dark"
    if dark:
        background = "radial-gradient(circle at 12% 5%, #25324a 0, #151d2c 38%, #101622 100%)"
        foreground = "#edf2fb"
        muted = "#aab6ca"
        surface = "rgba(28, 39, 58, 0.82)"
        line = "#47566e"
        empty = "#65748c"
        glow = "0 22px 60px rgba(0, 0, 0, 0.30)"
    else:
        background = "radial-gradient(circle at 12% 5%, #ffffff 0, #f2f5ff 44%, #eef1f8 100%)"
        foreground = "#20263a"
        muted = "#68738a"
        surface = "rgba(255, 255, 255, 0.82)"
        line = "#cbd3e2"
        empty = "#a8b2c5"
        glow = "0 22px 60px rgba(49, 67, 111, 0.12)"

    cell_rules = []
    for position in range(9):
        borders = []
        if position % 3 != 2:
            borders.append(f"border-right: 2px solid {line} !important;")
        if position < 6:
            borders.append(f"border-bottom: 2px solid {line} !important;")
        cell_rules.append(
            f".stApp .st-key-cell_{position} button {{ background: transparent !important; border: 0 !important; {''.join(borders)} }}"
        )
        mark = st.session_state.board[position]
        if mark:
            color = "#6d7cff" if mark == "X" else "#ff927e"
            cell_rules.append(
                f".stApp .st-key-cell_{position} button {{ color: {color} !important; }}"
            )
        else:
            cell_rules.append(
                f".stApp .st-key-cell_{position} button {{ color: {empty} !important; }}"
            )
        # Streamlit renders button labels as markdown paragraphs; make the mark
        # inherit the large cell font instead of the normal body-text size.
        cell_rules.append(
            f".stApp .st-key-cell_{position} button p {{ font-size: clamp(2.7rem, 10vw, 5rem) !important; "
            f"line-height: 1 !important; margin: 0 !important; color: inherit !important; }}"
        )
        if position in (st.session_state.winning_line or ()):
            cell_rules.append(
                f".stApp .st-key-cell_{position} button {{ background: rgba(126, 211, 170, 0.28) !important; }}"
            )

    styles = f"""
    <style>
      .stApp {{ background: {background}; color: {foreground}; }}
      .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3 {{ color: {foreground}; }}
      .stApp [data-testid="stHeader"] {{ background: transparent; }}
      .block-container {{ max-width: 900px; padding-top: 1.6rem; padding-bottom: 3rem; }}
      .stApp .stCaption {{ color: {muted}; }}
      .stApp .stButton > button {{ border-radius: 0.9rem; color: {foreground} !important;
        background: {surface} !important; border: 1px solid {line} !important;
        transition: transform 140ms ease, box-shadow 140ms ease; }}
      .stApp .stButton > button:hover:not(:disabled) {{ transform: translateY(-1px); box-shadow: {glow}; }}
      .stApp [role="radio"] {{ color: {foreground} !important; background: {surface} !important; }}
      .stApp [role="radio"] p {{ color: {foreground} !important; }}
      .stApp [role="radio"][aria-checked="true"] {{ color: white !important; background: #6268e9 !important; }}
      .stApp [role="radio"][aria-checked="true"] p {{ color: white !important; }}
      .stApp .st-key-setup_home button, .stApp .st-key-change_settings button,
      .stApp .st-key-return_home button, .stApp .st-key-reset_statistics button {{
        color: {foreground} !important; background: {surface} !important; border: 1px solid {line} !important;
      }}
      .stApp .st-key-play_now button, .stApp .st-key-start_game button,
      .stApp .st-key-play_again button {{
        border: 0 !important; font-weight: 700; min-height: 3.1rem;
        background: linear-gradient(110deg, #5865e8, #8171ed) !important; color: white !important;
      }}
      .stApp .st-key-board_surface {{ width: 100%; max-width: 620px; margin: 0 auto; background: {surface};
        border-radius: 1.4rem; box-shadow: {glow}; padding: clamp(0.5rem, 2.5vw, 1.2rem); }}
      .st-key-board_surface [data-testid="stHorizontalBlock"] {{ gap: 0 !important; }}
      .st-key-board_surface [data-testid="column"] {{ padding: 0 !important; }}
      .stApp .st-key-cell_0 button, .stApp .st-key-cell_1 button, .stApp .st-key-cell_2 button,
      .stApp .st-key-cell_3 button, .stApp .st-key-cell_4 button, .stApp .st-key-cell_5 button,
      .stApp .st-key-cell_6 button, .stApp .st-key-cell_7 button, .stApp .st-key-cell_8 button {{
        width: 100% !important; min-width: 0 !important;
        height: clamp(4.5rem, 19vw, 8.5rem) !important;
        min-height: clamp(4.5rem, 19vw, 8.5rem) !important;
        max-height: 8.5rem !important; aspect-ratio: 1 / 1;
        border: 0 !important; border-radius: 0 !important; background: transparent;
        padding: 0 !important; font-size: clamp(2.7rem, 10vw, 5rem) !important;
        font-weight: 750 !important; line-height: 1 !important; box-shadow: none !important;
      }}
      .stApp .st-key-cell_0 button:disabled, .stApp .st-key-cell_1 button:disabled,
      .stApp .st-key-cell_2 button:disabled, .stApp .st-key-cell_3 button:disabled,
      .stApp .st-key-cell_4 button:disabled, .stApp .st-key-cell_5 button:disabled,
      .stApp .st-key-cell_6 button:disabled, .stApp .st-key-cell_7 button:disabled,
      .stApp .st-key-cell_8 button:disabled {{ opacity: 1 !important; cursor: default; }}
      .stApp .st-key-cell_0 button:hover:not(:disabled), .stApp .st-key-cell_1 button:hover:not(:disabled),
      .stApp .st-key-cell_2 button:hover:not(:disabled), .stApp .st-key-cell_3 button:hover:not(:disabled),
      .stApp .st-key-cell_4 button:hover:not(:disabled), .stApp .st-key-cell_5 button:hover:not(:disabled),
      .stApp .st-key-cell_6 button:hover:not(:disabled), .stApp .st-key-cell_7 button:hover:not(:disabled),
      .stApp .st-key-cell_8 button:hover:not(:disabled) {{ background: rgba(109, 124, 255, 0.10) !important; }}
      .hero-panel {{ display: grid; grid-template-columns: 1.2fr 0.8fr; align-items: center; gap: 1.5rem;
        background: {surface}; border: 1px solid {line}; border-radius: 1.5rem; padding: clamp(1.2rem, 4vw, 2.2rem);
        box-shadow: {glow}; margin: 0.8rem 0 1.4rem; }}
      .hero-kicker {{ color: #737ef2; font-size: 0.78rem; font-weight: 800; letter-spacing: 0.16em; text-transform: uppercase; }}
      .hero-title {{ color: {foreground}; font-size: clamp(2.15rem, 6vw, 3.7rem); font-weight: 800; letter-spacing: -0.055em; line-height: 1.03; margin: 0.55rem 0; }}
      .hero-copy {{ color: {muted}; max-width: 32rem; font-size: 1.05rem; line-height: 1.65; }}
      .hero-board {{ display: grid; grid-template-columns: repeat(3, 1fr); width: min(100%, 250px); aspect-ratio: 1 / 1;
        padding: .55rem; border-radius: 1.7rem; justify-self: center;
        background: linear-gradient(145deg, rgba(112, 125, 255, .20), rgba(175, 143, 255, .12));
        filter: drop-shadow(0 18px 24px rgba(75, 83, 145, .2)); }}
      .hero-cell {{ display: flex; align-items: center; justify-content: center; min-width: 0;
        color: #6d7cff; font-size: clamp(2.2rem, 7vw, 3.8rem); font-weight: 800; }}
      .hero-cell:nth-child(-n+6) {{ border-bottom: 2px solid {line}; }}
      .hero-cell:not(:nth-child(3n)) {{ border-right: 2px solid {line}; }}
      .hero-cell.hero-o {{ color: #ff927e; }}
      .stats-label {{ color: {muted}; font-size: 0.75rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }}
      .result-card {{ background: {surface}; border: 1px solid {line}; border-radius: 1.2rem; padding: 1rem 1.2rem; box-shadow: {glow}; }}
      @media (max-width: 620px) {{ .hero-panel {{ grid-template-columns: 1fr; }} .hero-art {{ max-width: 190px; }} }}
      {''.join(cell_rules)}
    </style>
    """
    st.html(styles)


def render_top_bar():
    st.markdown("**:material/grid_3x3:  TIC-TAC-TOE AI**")


def percentage(statistics, key):
    """Calculate a historical outcome share, never a prediction."""
    games_played = statistics["games_played"]
    return 0.0 if games_played == 0 else 100 * statistics[key] / games_played


def render_statistics():
    """Show completed-game counts and historical outcome rates."""
    statistics = st.session_state.statistics
    st.subheader("Match record", anchor=False)
    stat_columns = st.columns(4)
    labels = (
        ("Human wins", "human_wins"),
        ("AI wins", "ai_wins"),
        ("Draws", "draws"),
        ("Games played", "games_played"),
    )
    for column, (label, key) in zip(stat_columns, labels):
        with column:
            with st.container(border=True):
                st.metric(label, statistics[key])
                if key != "games_played":
                    st.caption(f"{percentage(statistics, key):.1f}% historical")
                else:
                    st.caption("Completed matches")

    with st.expander("Reset statistics"):
        st.checkbox(
            "I understand this clears the saved match record.",
            key="reset_confirmation",
        )
        st.button(
            "Reset statistics",
            key="reset_statistics",
            on_click=reset_statistics,
            disabled=not st.session_state.reset_confirmation,
        )
        if st.session_state.statistics_save_error:
            st.warning("The score is updated for this session, but could not be saved to the local JSON file.")


def render_home():
    hero_board = """
    <div class="hero-board" role="img" aria-label="Decorative tic-tac-toe board with X and O marks">
      <div class="hero-cell">×</div><div class="hero-cell">&nbsp;</div><div class="hero-cell">&nbsp;</div>
      <div class="hero-cell">&nbsp;</div><div class="hero-cell hero-o">○</div><div class="hero-cell">&nbsp;</div>
      <div class="hero-cell">&nbsp;</div><div class="hero-cell">&nbsp;</div><div class="hero-cell">×</div>
    </div>
    """
    left, right = st.columns([1.25, 0.75], vertical_alignment="center")
    with left:
        st.html('<div class="hero-kicker">A classic strategy game</div>')
        st.title("Tic-Tac-Toe AI", anchor=False)
        st.markdown(
            "A quick match of wits against a computer that searches ahead. "
            "Pick your challenge, make a line, and see how far strategy takes you.",
            text_alignment="left",
        )
        st.button(
            "Play now",
            key="play_now",
            type="primary",
            icon=":material/play_arrow:",
            on_click=open_setup,
            width="content",
        )
        st.caption("Powered by Minimax adversarial search. No network connection required.")
    with right:
        st.html(
            f'<div class="result-card" style="min-height:300px;display:flex;align-items:center;justify-content:center">{hero_board}</div>'
        )

    st.space("medium")
    st.markdown("#### Choose how you play")
    info_columns = st.columns(3)
    for column, title, description in zip(
        info_columns,
        ("Easy", "Medium", "Hard"),
        (
            "A random legal move. Unpredictable and beatable.",
            "A short Minimax search that spots immediate tactics.",
            "Complete Minimax search. Optimal play can force a draw.",
        ),
    ):
        with column:
            with st.container(border=True):
                st.markdown(f"**{title}**")
                st.caption(description)
    render_statistics()


def render_setup():
    st.button("Home", key="setup_home", icon=":material/arrow_back:", on_click=return_home)
    st.title("Set up your match", anchor=False)
    st.caption("Choose who opens and the level of challenge. X always moves first.")

    with st.container(border=True):
        st.segmented_control(
            "Starting player",
            options=("Human", "AI"),
            key="selected_starter",
            help="The first player receives X, following standard Tic-Tac-Toe rules.",
        )
        st.segmented_control(
            "AI difficulty",
            options=("Easy", "Medium", "Hard"),
            key="selected_difficulty",
            help="Easy is random; Medium searches a few plies; Hard searches to terminal states.",
        )
        if st.session_state.selected_starter == "Human":
            st.caption("You will play X. The AI will play O.")
        else:
            st.caption("The AI will play X first. You will play O.")
        st.button(
            "Start game",
            key="start_game",
            type="primary",
            icon=":material/sports_esports:",
            on_click=start_selected_game,
            width="stretch",
        )


def render_board():
    board = st.session_state.board
    winning_cells = set(st.session_state.winning_line or ())
    with st.container(key="board_surface", border=True):
        for row in range(3):
            columns = st.columns(3, gap=None)
            for column in range(3):
                position = row * 3 + column
                mark = board[position]
                label = mark if mark != " " else "·"
                columns[column].button(
                    label,
                    key=f"cell_{position}",
                    disabled=(st.session_state.game_over or mark != " " or st.session_state.ai_pending),
                    on_click=play_human_move,
                    args=(position,),
                    help=f"Square {position + 1}" if mark == " " else f"Square {position + 1}: {mark}",
                    width="stretch",
                )
    if winning_cells:
        st.caption("Winning line: " + " · ".join(str(position + 1) for position in sorted(winning_cells)))


def game_status():
    result = st.session_state.game_result
    if result == "human":
        return "success", "You win!"
    if result == "ai":
        return "error", "AI wins!"
    if result == "draw":
        return "info", "It's a draw!"
    if st.session_state.ai_pending:
        return "info", "AI is thinking…"
    if st.session_state.last_move_by == "ai":
        return "info", "AI has played. Your turn — make your move."
    return "info", "Your turn — make your move."


def render_game():
    st.caption(
        f"{st.session_state.active_difficulty} · You are {st.session_state.human_symbol} · "
        f"AI is {st.session_state.ai_symbol} · {st.session_state.active_starter} starts"
    )
    status_slot = st.empty()
    if st.session_state.ai_pending:
        status_slot.info("AI is thinking…", icon=":material/psychology:")
        make_ai_move()

    # Render after the AI move so a just-created winning line gets highlighted.
    render_styles()
    status_type, message = game_status()
    if status_type == "success":
        status_slot.success(message, icon=":material/emoji_events:")
    elif status_type == "error":
        status_slot.error(message, icon=":material/smart_toy:")
    else:
        status_slot.info(message, icon=":material/person:" if not st.session_state.game_over else None)

    render_board()

    if st.session_state.game_over:
        if st.session_state.statistics_save_error:
            st.warning("This result is counted for this session, but the local statistics file could not be updated.")
        play_col, settings_col, home_col = st.columns(3)
        with play_col:
            st.button(
                "Play again",
                key="play_again",
                type="primary",
                icon=":material/replay:",
                on_click=play_again,
                width="stretch",
            )
        with settings_col:
            st.button(
                "Change settings",
                key="change_settings",
                icon=":material/tune:",
                on_click=change_settings,
                width="stretch",
            )
        with home_col:
            st.button(
                "Return home",
                key="return_home",
                icon=":material/home:",
                on_click=return_home,
                width="stretch",
            )

    render_statistics()


def render_ai_explanation():
    with st.expander("Inside the AI mind", icon=":material/psychology:"):
        st.markdown(
            "**Minimax** is an adversarial search: the AI explores possible board states "
            "and assumes the opponent will answer as well as possible. The AI maximizes "
            "its score, while the opponent is modeled as minimizing that same score."
        )
        st.markdown(
            "- **+1** means an AI win. **−1** means a human win. **0** means a draw.\n"
            "- **Hard** checks every legal continuation and chooses randomly only among "
            "moves with the same best score. That preserves optimal play.\n"
            "- **Medium** stops after a short search and estimates open lines, so deeper "
            "plans can be missed.\n"
            "- **Easy** chooses a random empty square, so it can overlook a winning move "
            "or a block."
        )
        st.code(
            "Current board\n"
            "   ├─ AI move A → opponent's strongest reply → score\n"
            "   ├─ AI move B → opponent's strongest reply → score\n"
            "   └─ AI chooses the move with the highest worst-case score",
            language="text",
        )
        st.caption(
            "Alpha-beta pruning can skip branches that cannot affect the final choice. "
            "This project uses plain Minimax so every branch remains visible; pruning is not implemented."
        )


initialize_state()
render_top_bar()

if st.session_state.screen == "home":
    render_styles()
    render_home()
elif st.session_state.screen == "setup":
    render_styles()
    render_setup()
else:
    render_game()

render_ai_explanation()
