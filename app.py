"""Brain Art Online: Flask routes. Game rules live in the games/ folder."""

# ==============================================================
#  IMPORTS
# ==============================================================
import random
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path
import chess
from flask import Flask, render_template, request, session, redirect, url_for, abort
from games import tictactoe, chess_ai, sudoku, hangman, connect4, material

# ==============================================================
#  APP SETUP
# ==============================================================
app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
DB = "scores.db"
STATE = {}  # running games, kept on the server so players cannot edit them
CPU = "Computer"


# ==============================================================
#  DATABASE : saving scores
# ==============================================================
def query(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        return con.execute(sql, args).fetchall()


query("CREATE TABLE IF NOT EXISTS results (name TEXT, game TEXT, result TEXT)")


def record(game, players, winner):
    """Save a finished game. winner is 0, 1 or None (draw). The CPU is not ranked."""
    for i, name in enumerate(players):
        if name != CPU:
            result = "draw" if winner is None else "win" if winner == i else "loss"
            query("INSERT INTO results VALUES (?, ?, ?)", (name, game, result))


# ==============================================================
#  BACKGROUNDS : page pictures and button pictures
# ==============================================================
# To use your own picture, put it in static/bg/ with one of these names (.jpg, .png or .webp).
PAGES = ["intro", "home", "tictactoe", "chess", "sudoku", "hangman", "connect4"]
BUTTONS = {
    "button-tictactoe": "tictactoe",
    "button-chess": "chess",
    "button-sudoku": "sudoku",
    "button-hangman": "hangman",
    "button-connect4": "connect4",
    "leaderboard": "home",
    "play-cpu": None,
    "play-friend": None,
}


@app.context_processor
def backgrounds():
    """Use your picture if it exists, otherwise the built-in pattern."""
    css = []
    for name, pattern in [(p, p) for p in PAGES] + list(BUTTONS.items()):
        own = next(
            (
                f"{name}.{ext}"
                for ext in ("jpg", "jpeg", "png", "webp")
                if (Path(app.static_folder) / "bg" / f"{name}.{ext}").is_file()
            ),
            None,
        )
        file = own or (f"{pattern}.svg" if pattern else None)
        image = f'url("{url_for("static", filename="bg/" + file)}")' if file else "none"
        css.append(f"--{name}-img:{image};--{name}-size:{'cover' if own else 'auto'}")
    # Home screen button pictures: static/thumbs/<game>.png (or .jpg, .jpeg, .webp)
    thumbs = {}
    for game in ("tictactoe", "chess", "sudoku", "hangman", "connect4"):
        file = next(
            (
                f"{game}.{ext}"
                for ext in ("png", "jpg", "jpeg", "webp")
                if (Path(app.static_folder) / "thumbs" / f"{game}.{ext}").is_file()
            ),
            None,
        )
        thumbs[game] = url_for("static", filename="thumbs/" + file) if file else None
    return {"bg_vars": ";".join(css), "thumbs": thumbs}


# ==============================================================
#  PLAYER SESSION : names, mode and running games
# ==============================================================
def games_of_user():
    return STATE.setdefault(session["id"], {})


def new_settings():
    """Mode and names come from the intro screen; level comes from the New Game form."""
    mode = session.get("mode", "cpu")
    level = "hard" if request.form.get("level") == "hard" else "easy"
    second = session["friend"] if mode == "2p" else CPU
    return {"mode": mode, "level": level, "players": [session["name"], second]}


@app.before_request
def need_name():
    if request.endpoint not in ("intro", "static") and ("id" not in session):
        return redirect(url_for("intro"))


# ==============================================================
#  INTRO SCREEN
# ==============================================================
@app.route("/", methods=["GET", "POST"])
def intro():
    """First screen: about the site, player names, and CPU or friend."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()[:20] or "Player"
        session["name"] = "Player" if name == CPU else name
        session["mode"] = "2p" if request.form.get("mode") == "2p" else "cpu"
        session["friend"] = request.form.get("friend", "").strip()[:20]
        if session["mode"] == "2p" and session["friend"] in ("", CPU, session["name"]):
            session["friend"] = "Player 2"
        session["id"] = secrets.token_hex(8)  # new id, so old games are cleared
        return redirect(url_for("home"))
    return render_template("intro.html")


# ==============================================================
#  HOME SCREEN : game buttons and leaderboard
# ==============================================================
@app.route("/home")
def home():
    """Game buttons with the leaderboard beside them."""
    game = request.args.get("game", "")
    rows = query(
        """SELECT name, SUM(result='win') AS w, SUM(result='loss'), SUM(result='draw'),
                           SUM(CASE result WHEN 'win' THEN 3 WHEN 'draw' THEN 1 ELSE 0 END) AS points
                    FROM results WHERE ? = '' OR game = ?
                    GROUP BY name ORDER BY points DESC, w DESC LIMIT 10""",
        (game, game),
    )
    return render_template(
        "home.html",
        rows=rows,
        game=game,
        names=["Tic-tac-toe", "Chess", "Sudoku", "Hangman", "Connect Four"],
    )


# ==============================================================
#  TIC-TAC-TOE
# ==============================================================
@app.route("/tictactoe", methods=["GET", "POST"])
def play_tictactoe():
    games = games_of_user()
    if "ttt" not in games or "new" in request.form:
        games["ttt"] = dict(new_settings(), board=[" "] * 9, turn=0)
    g = games["ttt"]
    if request.method == "POST":
        i = request.form.get("cell", type=int)
        board = g["board"]
        cpu_turn = g["mode"] == "cpu" and g["turn"] == 1
        moved = False
        if not tictactoe.winner(board):
            if cpu_turn and "cpu" in request.form:
                board[tictactoe.ai_move(board, g["level"])] = "O"
                moved = True
            elif not cpu_turn and i is not None and i in range(9) and board[i] == " ":
                board[i] = "XO"[g["turn"]]
                moved = True
        if moved:
            g["turn"] = 1 - g["turn"]
            result = tictactoe.winner(board)
            if result:
                record(
                    "Tic-tac-toe",
                    g["players"],
                    None if result == "draw" else "XO".index(result),
                )
        return redirect(url_for("play_tictactoe"))
    result = tictactoe.winner(g["board"])
    if result:
        status = (
            "Draw!" if result == "draw" else g["players"]["XO".index(result)] + " wins!"
        )
    else:
        status = f"{g['players'][g['turn']]}'s turn ({'XO'[g['turn']]})"
    thinking = g["mode"] == "cpu" and g["turn"] == 1 and not result
    return render_template("tictactoe.html", g=g, status=status, thinking=thinking)


# ==============================================================
#  CHESS
# ==============================================================
def chess_status(g):
    board = g["board"]
    names = {g["colour"]: g["players"][0], not g["colour"]: g["players"][1]}
    outcome = board.outcome(claim_draw=True)
    if outcome is None:
        check = " - check!" if board.is_check() else ""
        return f"{names[board.turn]}'s turn ({'White' if board.turn else 'Black'}){check}"
    if outcome.winner is None:
        return "Draw: " + outcome.termination.name.replace("_", " ").lower()
    return f"Checkmate! {names[outcome.winner]} wins"


@app.route("/chess", methods=["GET", "POST"])
def play_chess():
    games = games_of_user()
    if "chess" not in games or "new" in request.form:
        choice = request.form.get("colour", "white")
        if choice not in ("white", "black", "random"):
            choice = "white"
        colour = (
            random.choice([chess.WHITE, chess.BLACK])
            if choice == "random"
            else choice == "white"
        )
        games["chess"] = dict(
            new_settings(),
            board=chess.Board(),
            selected=None,
            saved=False,
            flip_wait=False,
            choice=choice,
            colour=colour,
        )
    g = games["chess"]
    board = g["board"]
    if request.method == "POST":
        square = request.form.get("square", type=int)
        cpu_turn = g["mode"] == "cpu" and board.turn != g["colour"]
        if "flip" in request.form:
            g["flip_wait"] = False
        elif cpu_turn:
            if "cpu" in request.form and not board.outcome(claim_draw=True):
                board.push(chess_ai.best_move(board, g["level"]))
        elif (
            not g["flip_wait"]
            and square is not None
            and square in range(64)
            and not board.outcome(claim_draw=True)
        ):
            move = next(
                (
                    m
                    for m in board.legal_moves
                    if m.from_square == g["selected"]
                    and m.to_square == square
                    and m.promotion in (None, chess.QUEEN)
                ),
                None,
            )
            if move:
                board.push(move)
                g["selected"] = None
                g["flip_wait"] = g["mode"] == "2p" and not board.outcome(claim_draw=True)
            else:
                piece = board.piece_at(square)
                g["selected"] = square if piece and piece.color == board.turn else None
        outcome = board.outcome(claim_draw=True)
        if outcome and not g["saved"]:
            winner = (
                None
                if outcome.winner is None
                else 0 if outcome.winner == g["colour"] else 1
            )
            record("Chess", g["players"], winner)
            g["saved"] = True
        return redirect(url_for("play_chess"))

    # In 2-player mode the board flips so each player sees their own side at the bottom.
    viewer = not board.turn if g["flip_wait"] else board.turn
    bottom = (
        viewer if g["mode"] == "2p" else g["colour"]
    )  # whose side is nearest the player
    flipped = bottom == chess.BLACK
    targets = {m.to_square for m in board.legal_moves if m.from_square == g["selected"]}
    last = board.peek() if board.move_stack else None
    cells = []
    for row in range(8):
        for col in range(8):
            sq = chess.square(7 - col, row) if flipped else chess.square(col, 7 - row)
            piece = board.piece_at(sq)
            css = (
                "light" if (chess.square_file(sq) + chess.square_rank(sq)) % 2 else "dark"
            )
            if last and sq in (last.from_square, last.to_square):
                css += " last"
            if sq == g["selected"]:
                css += " selected"
            if sq in targets:
                css += " target"
            symbol = ""
            if piece:
                css += " white" if piece.color else " black"
                symbol = (
                    chess.UNICODE_PIECE_SYMBOLS[piece.symbol().lower()] + "︎"
                )  # solid shapes
            cells.append((sq, css, symbol, chess.square_name(sq)))
    thinking = (
        g["mode"] == "cpu"
        and board.turn != g["colour"]
        and not board.outcome(claim_draw=True)
    )
    taken = material.captured(board)
    names = {g["colour"]: g["players"][0], not g["colour"]: g["players"][1]}
    sides = [
        {
            "name": names[c],
            "colour": "White" if c else "Black",
            "victims": "black" if c else "white",
            "pieces": [
                chess.UNICODE_PIECE_SYMBOLS[chess.piece_symbol(p)] + "\ufe0e"
                for p in taken[c]
            ],
            "lead": material.advantage(board, c),
        }
        for c in (not bottom, bottom)
    ]  # opponent above the board, you below
    return render_template(
        "chess.html",
        g=g,
        cells=cells,
        status=chess_status(g),
        thinking=thinking,
        top=sides[0],
        low=sides[1],
    )


# ==============================================================
#  SUDOKU
# ==============================================================
def sudoku_end(g):
    """Record the result once, when the grid is full."""
    if 0 not in g["grid"]:
        if g["mode"] == "2p":
            a, b = g["points"]
            winner = None if a == b else 0 if a > b else 1
            record("Sudoku", g["players"], winner)
        else:  # solo: a win means fewer than 3 mistakes and no full solve
            record("Sudoku", g["players"][:1], 0 if g["mistakes"] < 3 else 1)


@app.route("/sudoku", methods=["GET", "POST"])
def play_sudoku():
    games = games_of_user()
    if "sudoku" not in games or "new" in request.form:
        settings = new_settings()
        puzzle, solution = sudoku.generate(settings["level"])
        games["sudoku"] = dict(
            settings,
            puzzle=puzzle,
            grid=puzzle[:],
            solution=solution,
            selected=None,
            turn=0,
            points=[0, 0],
            mistakes=0,
            message="",
        )
    g = games["sudoku"]
    if request.method == "POST":
        cell = request.form.get("cell", type=int)
        number = request.form.get("number", type=int)
        action = request.form.get("action")
        sel = g["selected"]
        if cell is not None and cell in range(81):
            g["selected"], g["message"] = cell, ""
        elif action == "hint" and g["mode"] == "cpu" and 0 in g["grid"]:
            i = (
                sel
                if sel is not None and g["grid"][sel] == 0
                else sudoku.next_cell(g["grid"])
            )
            g["grid"][i], g["selected"], g["message"] = (
                g["solution"][i],
                i,
                "Hint used (counts as a mistake)",
            )
            g["mistakes"] += 1
            sudoku_end(g)
        elif action == "solve" and g["mode"] == "cpu" and 0 in g["grid"]:
            g["grid"] = g["solution"][:]
            g["message"] = "Solved by the computer"
            record("Sudoku", g["players"][:1], 1)
        elif (
            number is not None
            and number in range(1, 10)
            and sel is not None
            and g["grid"][sel] == 0
        ):
            if g["solution"][sel] == number:
                g["grid"][sel] = number
                g["points"][g["turn"]] += 1
                g["message"] = "Correct!"
                sudoku_end(g)
            else:
                g["mistakes"] += 1
                g["message"] = f"{number} is wrong there"
            if g["mode"] == "2p":
                g["turn"] = 1 - g["turn"]
        return redirect(url_for("play_sudoku"))
    return render_template("sudoku.html", g=g, done=0 not in g["grid"])


# ==============================================================
#  HANGMAN
# ==============================================================
@app.route("/hangman", methods=["GET", "POST"])
def play_hangman():
    games = games_of_user()
    error = ""
    if request.method == "POST" and "new" in request.form:
        settings = new_settings()
        if settings["mode"] == "cpu":
            word, hint = hangman.random_word()
        else:
            word = hangman.clean(request.form.get("word", ""))
            hint = request.form.get("hint", "").strip()[:30] or "no hint"
        if word:
            games["hangman"] = dict(settings, word=word, hint=hint, guessed=set())
            return redirect(url_for("play_hangman"))
        error = "Secret word must be 3 to 15 letters."
    if "hangman" not in games and session.get("mode") != "2p":
        word, hint = hangman.random_word()
        games["hangman"] = {
            "mode": "cpu",
            "players": [session["name"], CPU],
            "word": word,
            "hint": hint,
            "guessed": set(),
        }
    g = games.get("hangman")
    if g is None:  # 2-player: wait for the friend to type a word
        return render_template("hangman.html", g=None, error=error)
    wrong = len(g["guessed"] - set(g["word"]))
    won = hangman.solved(g["word"], g["guessed"])
    over = won or wrong >= hangman.LIVES
    if request.method == "POST" and not error:
        letter = request.form.get("letter", "")
        if (
            len(letter) == 1
            and "a" <= letter <= "z"
            and not over
            and letter not in g["guessed"]
        ):
            g["guessed"].add(letter)
            if hangman.solved(g["word"], g["guessed"]):
                record("Hangman", g["players"], 0)
            elif len(g["guessed"] - set(g["word"])) >= hangman.LIVES:
                record("Hangman", g["players"], 1)
        return redirect(url_for("play_hangman"))
    return render_template(
        "hangman.html",
        g=g,
        wrong=wrong,
        won=won,
        over=over,
        left=hangman.LIVES - wrong,
        error=error,
    )


# ==============================================================
#  CONNECT FOUR
# ==============================================================
CONNECT4_COLOURS = ["Red", "Blue"]  # first player = red, second player = blue


@app.route("/connect4", methods=["GET", "POST"])
def play_connect4():
    games = games_of_user()
    if "c4" not in games or "new" in request.form:
        games["c4"] = dict(new_settings(), board=connect4.new_board(), turn=0)
    g = games["c4"]
    if request.method == "POST":
        board = g["board"]
        col = request.form.get("col", type=int)
        cpu_turn = g["mode"] == "cpu" and g["turn"] == 1
        cell = None  # the cell where the new piece lands
        if not connect4.winner(board):
            if cpu_turn and "cpu" in request.form:
                cell = connect4.drop(board, connect4.ai_move(board, g["level"]), "O")
            elif not cpu_turn and col in range(connect4.COLS):
                cell = connect4.drop(board, col, "XO"[g["turn"]])
        if cell is not None:  # the move was accepted
            g["turn"] = 1 - g["turn"]
            result = connect4.winner(board)
            if result:
                record(
                    "Connect Four",
                    g["players"],
                    None if result == "draw" else "XO".index(result),
                )
        return redirect(url_for("play_connect4"))
    result = connect4.winner(g["board"])
    if result:
        status = (
            "Draw!" if result == "draw" else g["players"]["XO".index(result)] + " wins!"
        )
    else:
        status = f"{g['players'][g['turn']]}'s turn ({CONNECT4_COLOURS[g['turn']]})"
    thinking = g["mode"] == "cpu" and g["turn"] == 1 and not result
    return render_template(
        "connect4.html",
        g=g,
        status=status,
        thinking=thinking,
        win_cells=connect4.winning_line(g["board"]) or (),
        columns=connect4.COLS,
    )


# ==============================================================
#  START THE SERVER
# ==============================================================
if __name__ == "__main__":
    app.run()
