import chess
import sys

peice_ranks = {
    "q": 100,
    "r": 50,
    "b": 35,
    "n": 30,
    "p": 10,
    "k": 0
}

pos_ranks = {
    "castleQ": 20,
    "castleK": 40,
    "threat_to": 20,
    "threat_from": -20,
}

MAX_DEPTH = 2

def break_fen(fen):
    position = str(fen).split(" ")
    position[0] = position[0].split("/")

    return position


def calc_favour(pos):
    w_score = 0
    b_score = 0
    for row in pos:
        for peice in row:
            if peice.islower() == False and peice.isalpha() == True: # For white peices
                w_score += peice_ranks[str(peice).lower()]
            if peice.islower() == True and peice.isalpha() == True: # For black peices
                b_score += peice_ranks[str(peice).lower()]
    return w_score,b_score

def can_castle(pos, turn):
    castle_str = pos[2]
    if turn == "w":
        return "K" in castle_str, "Q" in castle_str
    if turn == "b":
        return "k" in castle_str, "q" in castle_str
    raise ValueError("turn must be 'w' or 'b'")


def evaluate_board(board, perspective):
    position = break_fen(board.fen())
    white_score, black_score = calc_favour(position[0])

    white_kingside, white_queenside = can_castle(position, "w")
    black_kingside, black_queenside = can_castle(position, "b")

    if white_kingside:
        white_score += pos_ranks["castleK"]
    if white_queenside:
        white_score += pos_ranks["castleQ"]
    if black_kingside:
        black_score += pos_ranks["castleK"]
    if black_queenside:
        black_score += pos_ranks["castleQ"]

    score = white_score - black_score
    return score if perspective == "w" else -score


def calc_score(fut_board, current_depth, my_turn, init_turn):
    if fut_board.is_game_over():
        outcome = fut_board.outcome()
        if outcome.winner is None:
            return 0
        return 100000 if outcome.winner == (init_turn == "w") else -100000

    if current_depth > MAX_DEPTH:
        return evaluate_board(fut_board, init_turn)

    moves = {}
    for move in fut_board.legal_moves:
        fut_board.push(move)
        score = calc_score(fut_board, current_depth + 1, not my_turn, init_turn)
        fut_board.pop()
        moves[move.uci()] = score
    if not moves:
        return evaluate_board(fut_board, init_turn)

    if my_turn:
        if current_depth == 0:
            return max(moves, key=moves.get)
        return max(moves.values())

    if current_depth == 0:
        return min(moves, key=moves.get)
    return min(moves.values())


if __name__ == "__main__":
    board = chess.Board()

    while True:
        command = input()
        command = command.strip().split()
        if not command:
            continue

        match command[0]: # block for handling commands
            case "uci":
                print("id name AkChessBot\nid author akbanana7\nuciok", flush=True)

            case "isready":
                print("readyok", flush=True)

            case "go": # Handling for chess position calculation request
                if "depth" in command:
                    depth_index = command.index("depth")
                    if depth_index + 1 < len(command):
                        try:
                            MAX_DEPTH = int(command[depth_index + 1])
                        except ValueError:
                            pass

                if board.outcome() != None:
                    print("bestmove (none)", flush=True)
                    continue

                turn = "w" if board.turn == chess.WHITE else "b"
            
                fin_move = calc_score(board, 0, True, turn)

                print(f"bestmove {fin_move}", flush=True) # Output move

            case "position":
                if len(command) < 2:
                    continue

                try:
                    if command[1] == "startpos":
                        board = chess.Board()
                        moves_index = 2 if len(command) > 2 and command[2] == "moves" else None
                    elif command[1] == "fen":
                        moves_index = command.index("moves") if "moves" in command else len(command)
                        fen = " ".join(command[2:moves_index])
                        board = chess.Board(fen)
                    else:
                        continue

                    if moves_index is not None:
                        if moves_index == 2:
                            move_tokens = command[3:]
                        else:
                            move_tokens = command[moves_index + 1:]

                        for uci_move in move_tokens:
                            board.push(board.parse_uci(uci_move))
                except (ValueError, chess.IllegalMoveError, chess.InvalidMoveError):
                    continue

            case "ucinewgame":
                board = chess.Board()
            case "setoption":
                print("Received setoption", file=sys.stderr, flush=True)
            case "quit":
                break

    

    