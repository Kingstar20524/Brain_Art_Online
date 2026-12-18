# Architecture

Brain Art Online is a web-based gaming platform built using Flask.
It follows a modular client-server architecture, with separate
Python modules for each game.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Templating | Jinja2 |
| Database | SQLite |
| Testing | unittest |

## Project Structure

- `app.py` — Application entry point, routing and session management.
- `games/` — Game logic, rules and AI algorithms.
- `templates/` — HTML templates.
- `static/` — Stylesheets, scripts and assets.
- `scores.db` — Game results and leaderboard data.

## Game Modules

| Game | Core Algorithm |
|------|----------------|
| Tic-Tac-Toe | Minimax with Alpha-Beta Pruning |
| Chess | Negamax with Alpha-Beta Pruning |
| Sudoku | Backtracking |
| Hangman | Word selection and input validation |
| Connect Four | Negamax with heuristic evaluation |

## Application Flow

1. The player selects a game and game mode.
2. Flask initializes the game state.
3. The corresponding game module processes moves and AI decisions.
4. Flask renders the updated game interface.
5. Completed game results are stored in SQLite.

## Design Principles

- Keep game logic independent of the user interface.
- Maintain a separate module for each game.
- Store active game states in memory and results in SQLite.
- Prioritize simplicity, readability and maintainability.