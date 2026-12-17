# Brain Art Online
A Flask website with tic-tac-toe, chess, Sudoku, hangman, Connect Four and a leaderboard.
Each game supports 1 player and 2 players (pass and play).

## Run
    pip install -r requirements.txt
    python app.py
Open http://127.0.0.1:5000

Start at the intro screen, choose CPU or friend, then pick a game. The leaderboard is on the home screen.

## Test
    python -m unittest

## Files
| File | What it does |
|---|---|
| app.py | Web routes, game sessions, SQLite leaderboard |
| games/tictactoe.py | Minimax with alpha-beta pruning |
| games/connect4.py | Connect Four rules, negamax with alpha-beta pruning |
| games/chess_ai.py | Negamax with alpha-beta and capture search |
| games/material.py | Captured pieces and material score |
| games/sudoku.py | Backtracking generator and solver |
| games/hangman.py | Word list and rules |
| words.txt | Hangman words and hints (word,hint) |
| templates/, static/ | Pages and styling |

## Libraries
Flask (web server) and python-chess (chess rules only; the AI is our own code).

## Limits
Running games are kept in memory and reset when the server restarts. Players have no
passwords. The chess AI is for casual play.

## Credit
Based on game ideas from Python-World/python-mini-projects.
