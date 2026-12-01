# Tic-Tac-Toe AI — Minimax game

## Project overview

A local, human-versus-computer Tic-Tac-Toe game built with Python and Streamlit. It combines a responsive 3×3 board, a three-level AI, a persistent match record, and an in-app explanation of adversarial search. No account, external service, or network connection is needed to play.

## Objectives

- Model the board as a game state and legal placements as actions.
- Detect wins, draws, terminal states, and winning cells.
- Show how search depth changes an AI's decisions.
- Support either player starting while keeping X as the first mark.
- Record match outcomes once and preserve aggregate statistics locally.

## Technologies

- Python 3.9 or newer
- Streamlit 1.50 or newer
- Minimax implemented directly in Python
- pytest for automated tests
- VS Code is a suitable editor

## Project structure

```text
tic-tac-toe-ai/
├── app.py                       # Screens, callbacks, and Streamlit UI
├── game_logic.py                # Board rules, legal moves, and winner detection
├── minimax.py                   # Easy, Medium, and Hard decision-making
├── statistics_store.py          # Safe JSON loading and saving
├── stats.json                   # Created on the first completed game
├── requirements.txt
├── .streamlit/config.toml        # Coordinated light and dark themes
└── tests/
    ├── test_game.py
    ├── test_difficulty.py
    └── test_premium_features.py
```

## Playing the game

1. On the home screen, choose **Play now**.
2. Select who starts and the AI difficulty.
3. Press **Start game**. X always takes the first turn: if the AI starts, it plays X and the human plays O.
4. Make moves by selecting empty cells. The AI replies automatically.
5. After the match, choose **Play again**, **Change settings**, or **Return home**.

Use Streamlit's main menu (**⋮ → Settings → Theme**) to select Light, Dark, or System. The project defines matching light and dark palettes in `.streamlit/config.toml`, and the board keeps its dividing lines and distinct X/O colors in either theme.

## Difficulty levels

- **Easy:** chooses randomly from legal empty squares. It can miss immediate wins or blocks and can be beaten.
- **Medium:** uses a short Minimax search, then estimates unfinished boards using open lines. It spots immediate wins and blocks, but can miss deeper plans.
- **Hard:** searches to terminal states with full Minimax. It randomizes only among moves with the same optimal score, so tied choices do not weaken it. Against legal human play, the result is a draw or an AI win.

## How Minimax works

The board is the current **game state**. Every empty square is a possible **action**. Minimax simulates actions and replies to model an adversarial game: the AI maximizes its score while assuming the human chooses moves that minimize that score.

For Hard, terminal utility is **+1** for an AI win, **−1** for a human win, and **0** for a draw. Easy skips search and picks a legal move at random. Medium stops after a few plies and uses a small positional estimate at the search boundary. When more than one move has the same best score for Medium or Hard, the AI randomly chooses among those moves only.

The app explains the decision tree in **Inside the AI mind**. Alpha-beta pruning is described there as a way to skip branches that cannot change a choice. It is **not implemented**; plain Minimax is retained so the complete search is easy to follow.

## Scoreboard and persistence

The match record displays human wins, AI wins, draws, completed games, and each outcome's historical percentage. These rates describe recorded results; they are not predictions. The app stores only those four aggregate counts in `stats.json` beside `statistics_store.py`. It does not store player names or other personal data.

If the file is missing or contains invalid JSON, the app safely starts with zeroed counts. Statistics are saved atomically after each finished match, and a confirmation checkbox is required before clearing them. Set the `TIC_TAC_TOE_STATS_FILE` environment variable to choose a different local file path.

## Installation

From a terminal in this folder:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If this project already has an active `venv` folder, activate it with:

```powershell
.\venv\Scripts\Activate.ps1
```

## Run the app

```powershell
python -m streamlit run app.py
```

Open the local URL printed by Streamlit.

## Run tests

```powershell
python -m pytest tests/ -v
```

The suite checks game rules and post-game move blocking, both starting-player assignments, wins for either mark, Easy legality and mistakes, Medium tactics and beatability, Hard tactical decisions and optimality from either starting assignment, safe statistics persistence/reset, navigation, and one-time result recording.

## Limitations and future work

- The board and winning rules are fixed at 3×3.
- The JSON record is local to one installation and does not synchronize across devices.
- No alpha-beta pruning or search performance comparison is implemented.
- Future work could add a move-history display, alternate board sizes, or a side-by-side plain Minimax versus alpha-beta demonstration.
