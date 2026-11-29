"""Community (White) vs engine (Black). Rules by python-chess, engine and 3D board are our own."""
import random
import chess
import chess.svg
from svgkit import *

VALUE = {chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330, chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 0}
DEPTH = 3  # higher = stronger but slower
MATE = 100_000


def new_state(game=1, players=None, record=None):
    return {"game": game, "moves": [], "log": "New game. White to move.",
            "players": players or {}, "record": record or {"community": 0, "bot": 0, "draw": 0}}


def board_of(state):
    board = chess.Board()
    for uci in state["moves"]:  # replaying keeps repetition history, which a FEN alone loses
        board.push_uci(uci)
    return board


def token(state):
    return f'{state["game"]}-{len(state["moves"])}'


def over(board):
    return board.is_game_over(claim_draw=True)


def evaluate(board):
    score = 0
    for sq, p in board.piece_map().items():
        centre = 7 - (abs(chess.square_file(sq) - 3.5) + abs(chess.square_rank(sq) - 3.5))
        bonus = 0 if p.piece_type == chess.KING else centre * (8 if p.piece_type in (chess.PAWN, chess.KNIGHT) else 3)
        score += (VALUE[p.piece_type] + bonus) * (1 if p.color == board.turn else -1)
    return score


def ordered(board, moves):
    def key(m):
        victim = board.piece_type_at(m.to_square)
        return (VALUE.get(victim, 0) * 10 - VALUE[board.piece_type_at(m.from_square)]) if victim else 0
    return sorted(moves, key=key, reverse=True)


def quiet(board, alpha, beta, depth=4):
    stand = evaluate(board)
    if stand >= beta or depth == 0:
        return stand
    alpha = max(alpha, stand)
    for m in ordered(board, board.generate_legal_captures()):
        board.push(m)
        score = -quiet(board, -beta, -alpha, depth - 1)
        board.pop()
        if score >= beta:
            return score
        alpha = max(alpha, score)
    return alpha


def search(board, depth, alpha, beta, ply):
    if board.is_checkmate():
        return -MATE + ply
    if board.is_stalemate() or board.is_insufficient_material() or board.is_repetition(3) or board.halfmove_clock >= 100:
        return 0
    if depth == 0:
        return quiet(board, alpha, beta)
    for m in ordered(board, board.legal_moves):
        board.push(m)
        score = -search(board, depth - 1, -beta, -alpha, ply + 1)
        board.pop()
        if score >= beta:
            return score
        alpha = max(alpha, score)
    return alpha


def bot_move(board, seed):
    rng = random.Random(seed)
    best, best_score = [], -10 * MATE
    for m in ordered(board, board.legal_moves):
        board.push(m)
        score = -search(board, DEPTH - 1, -10 * MATE, -best_score + 13, 1)
        board.pop()
        if score > best_score:
            best_score = score
        best.append((score, m))
    return rng.choice([m for s, m in best if s >= best_score - 12])


def play(state, action, token_in, user, is_owner):
    """Apply one visitor command. Returns (accepted, message)."""
    board = board_of(state)
    if token_in != token(state):
        return False, "The board moved on before this click arrived. Refresh the profile and pick again."
    if action == "new":
        if not (over(board) or is_owner):
            return False, "A new game can start only after this one ends (the repo owner can reset any time)."
        state.update(new_state(state["game"] + 1, state["players"], state["record"]))
        return True, "New game started. You are White."
    if over(board):
        return False, "This game has ended. Use the new game link."
    try:
        move = board.parse_uci(action)
    except ValueError:
        return False, f"`{action}` is not a legal move here."
    said = f"@{user} played {board.san(move)}"
    board.push(move)
    state["moves"].append(move.uci())
    if not over(board):
        reply = bot_move(board, token(state))
        said += f", bot answered {board.san(reply)}"
        board.push(reply)
        state["moves"].append(reply.uci())
    state["players"][user] = state["players"].get(user, 0) + 1
    if over(board):
        result = board.result(claim_draw=True)
        key = {"1-0": "community", "0-1": "bot"}.get(result, "draw")
        state["record"][key] += 1
        said += f". Game over: {result}"
    state["log"] = said.replace("@", "")
    return True, said.replace(f"@{user}", "You", 1) + "."


# ---------- pseudo-3D board ----------
def point(f, r):
    """Board corner (file 0..8, rank 0..8) -> screen position on a tilted plane."""
    depth = r / 8                                   # 0 = near edge, 1 = far edge
    t = depth * 1.35 / (1 + 0.35 * depth)           # far ranks are squeezed
    half = 380 - 135 * t
    return 450 - half + (2 * half) * f / 8, 590 - 430 * t


def quad(f, r, **kw):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (point(f, r), point(f + 1, r), point(f + 1, r + 1), point(f, r + 1)))
    return f'<polygon points="{pts}" ' + " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items()) + "/>"


def render(state):
    board = board_of(state)
    status = (f"GAME OVER  {board.result(claim_draw=True)}" if over(board)
              else "YOUR MOVE · CHECK!" if board.is_check() else "YOUR MOVE · WHITE")
    b = [text(28, 40, "HOLO CHESS", 24, TEXT, SANS, 800), text(28, 62, f'GAME #{state["game"]}', 12, CYAN),
         text(872, 40, status, 16, AMBER, weight=700, anchor="end"),
         text(872, 62, state["log"][:70], 12, MUTED, anchor="end")]
    (ax, ay), (bx, by) = point(0, 0), point(8, 0)
    b.append(f'<polygon points="{ax},{ay} {bx},{by} {bx},{by+22} {ax},{ay+22}" fill="#0b1a2c" stroke="{CYAN}"/>')
    last = board.peek() if board.move_stack else None
    for r in range(7, -1, -1):
        for f in range(8):
            sq = chess.square(f, r)
            b.append(quad(f, r, fill="#31496b" if (f + r) % 2 else "#16233a", stroke="#4f78a8", stroke_width=".7"))
            if last and sq in (last.from_square, last.to_square):
                b.append(quad(f, r, fill=AMBER, opacity=".38"))
            if board.is_check() and sq == board.king(board.turn):
                b.append(quad(f, r, fill=RED, opacity=".75", **{"class": "pulse"}))
    for i in range(8):
        x, y = point(i + .5, 0)
        b.append(text(x, y + 40, "abcdefgh"[i], 13, CYAN, anchor="middle"))
        x, y = point(0, i + .5)
        b.append(text(x - 16, y + 4, i + 1, 13, CYAN, anchor="middle"))
    # draw far pieces first so near pieces overlap them
    for r in range(7, -1, -1):
        for f in range(8):
            piece = board.piece_at(chess.square(f, r))
            if not piece:
                continue
            cx, cy = point(f + .5, r + .34)
            width = point(f + 1, r + .5)[0] - point(f, r + .5)[0]
            size = min(width * .70, 62)
            glow = CYAN if piece.color else PINK
            b.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{width*.34:.1f}" ry="{width*.11:.1f}" fill="{glow}" opacity=".5"/>')
            art = chess.svg.PIECES[piece.symbol()]
            rim = "" if piece.color else f'style="filter:drop-shadow(0 0 2px {PINK})" '
            b.append(f'<g {rim}transform="translate({cx-size/2:.1f} {cy-size*.9:.1f}) scale({size/45:.4f})">{art}</g>')
    rec = state["record"]
    b.append(text(450, 650, f'ALL TIME   community {rec["community"]}  ·  bot {rec["bot"]}  ·  draws {rec["draw"]}', 13, MUTED, anchor="middle"))
    css = ".pulse{animation:p 1s infinite alternate}@keyframes p{to{opacity:.25}}"
    return doc(900, 670, "".join(b), f"Chess board, game {state['game']}. {status}", css)


def menu(state, link):
    board = board_of(state)
    if over(board):
        return f'### 🏁 [Start a new game]({link("chess", "new", token(state), "go")})'
    names = {1: "♙ Pawn", 2: "♘ Knight", 3: "♗ Bishop", 4: "♖ Rook", 5: "♕ Queen", 6: "♔ King"}
    groups = {}
    for m in sorted(board.legal_moves, key=lambda m: (board.piece_type_at(m.from_square), m.from_square, m.to_square)):
        key = (board.piece_type_at(m.from_square), chess.square_name(m.from_square))
        groups.setdefault(key, []).append(f'[`{board.san(m)}`]({link("chess", "move", token(state), m.uci())})')
    rows = [f"| {names[t]} on **{sq}** | {' '.join(ms)} |" for (t, sq), ms in groups.items()]
    return "\n".join(["| Piece | Click a move |", "|:--|:--|", *rows])
