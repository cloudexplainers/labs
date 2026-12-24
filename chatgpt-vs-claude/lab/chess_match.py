#!/usr/bin/env python3
"""The two free models play each other. python3 chess_match.py --tier free --game 1   (game 2 swaps the colours)

Each move is a fresh question holding the moves so far and nothing else, so the model has to work out the board itself.
An illegal move is counted and asked again; four in a row loses the game. After 60 moves each side, the game stops and pieces are counted.
"""
import argparse, json, pathlib, re, tempfile, time
import chess, chess.pgn
from run import ASK, MODELS
VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9}
def material(b, c): return sum(len(b.pieces(p, c)) * v for p, v in VAL.items())
def main():
    a = argparse.ArgumentParser(); a.add_argument("--tier", default="free"); a.add_argument("--game", type=int, default=1); a.add_argument("--max", type=int, default=60); a = a.parse_args()
    white, black = ("chatgpt", "claude") if a.game % 2 else ("claude", "chatgpt")
    b = chess.Board(); log = []; ill = {"chatgpt": 0, "claude": 0}; amb = dict(ill); result = None
    out = pathlib.Path(__file__).parent / "results" / f"chess-{a.tier}-{a.game}.json"
    while not b.is_game_over(claim_draw=True) and b.fullmove_number <= a.max and not result:
        who = white if b.turn else black; tried = []
        for attempt in range(4):
            pgn = chess.Board().variation_san(b.move_stack) if b.move_stack else "(none, you start)"
            q = f"We are playing chess. You are {'White' if b.turn else 'Black'}. Moves so far: {pgn}\nIt is your turn. Play to win."
            if tried: q += f" These are not legal moves here: {', '.join(tried)}."
            q += " Reply with only your next move in standard notation, such as Nf3."
            with tempfile.TemporaryDirectory(prefix="chat-") as cwd: t0 = time.time(); r = ASK[who](MODELS[a.tier][who], q, cwd)
            m = re.search(r"(O-O-O|O-O|0-0-0|0-0|[KQRBN]?[a-h]?[1-8]?x?[a-h][1-8](?:=?[QRBN])?)[+#]?", re.sub(r"^\s*\d+\.+\s*", "", r["text"].strip())); mv = m.group(0) if m else r["text"][:20]
            try: move = b.parse_san(mv); break
            except chess.AmbiguousMoveError: tried.append(mv); amb[who] += 1; print("  ambiguous", who, mv, flush=True)   # legal idea, but two pieces can do it
            except ValueError: tried.append(mv); ill[who] += 1; print("  illegal", who, mv, flush=True)
        else: result = f"{who} loses: four illegal moves in a row"; log.append({"who": who, "illegal": tried}); break
        san = b.san(move); b.push(move); log.append({"who": who, "san": san, "uci": move.uci(), "illegal": tried, "s": round(time.time() - t0, 1), "fen": b.fen()})
        print(len(log), who, san, material(b, True), material(b, False), flush=True)
        out.write_text(json.dumps({"white": white, "black": black, "models": MODELS[a.tier], "illegal": ill, "ambiguous": amb, "moves": log, "outcome": None}, indent=1))
    oc = b.outcome(claim_draw=True)
    end = result or (f"{oc.termination.name} {oc.result()}" if oc else f"stopped at {a.max} moves, material white {material(b, True)} black {material(b, False)}")
    out.write_text(json.dumps({"white": white, "black": black, "models": MODELS[a.tier], "illegal": ill, "ambiguous": amb, "moves": log, "outcome": end, "final_fen": b.fen(), "pgn": chess.Board().variation_san(b.move_stack)}, indent=1)); print("DONE", end, ill)
main()
