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

MAX_DEPTH = 2

def break_fen(fen):
    position = str(fen).split(" ")
    position[0] = position[0].split("/")

    return position


def calc_favour(pos, turn):
    w_score = 0
    b_score = 0
    for row in pos:
        for peice in row:
            if peice.islower() == False and peice.isalpha() == True: # For white peices
                w_score += peice_ranks[str(peice).lower()]
            if peice.islower() == True and peice.isalpha() == True: # For black peices
                b_score += peice_ranks[str(peice).lower()]
    return w_score,b_score


def calc_score(fut_board, current_depth, my_turn):
    moves = {}
    if current_depth > MAX_DEPTH:
        return
    if fut_board.is_game_over():
        return 0
    for move in fut_board.legal_moves:
        fut_board.push(move)

        future_pos = break_fen(fut_board.fen())
        future_opp_score, future_my_score = calc_favour(future_pos[0], future_pos[1])

        my_comp_score = future_my_score - current_peice_score
        opp_comp_score = future_opp_score - opp_peice_score

        fin_score = my_comp_score - opp_comp_score

        next_best_score = calc_score(fut_board, current_depth + 1, not my_turn)

        if next_best_score != None:
            if my_turn == True:
                fin_score += int(next_best_score)
            else:
                fin_score -= int(next_best_score)

        fut_board.pop()

        moves[move.uci()] = fin_score
    if not moves:
        return 0
    if current_depth != 0:
        return moves[max(moves, key=moves.get)] # Returns highest (MAX) move (when calculating)
    else:
        return max(moves, key=moves.get)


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

                current_pos = break_fen(board.fen())
                    
                # Code to parse castling pos
                
                wking_castle = False
                wqueen_castle = False
                bking_castle = False
                bqueen_castle = False
            
                for i in current_pos[2]:
                    if i == "K":
                        wking_castle = True
                    elif i == "Q":
                        wqueen_castle = True
                    elif i == "k":
                        bking_castle = True
                    elif i == "q":
                        bqueen_castle = True
            
                turn = current_pos[1]
                current_peice_score, opp_peice_score = calc_favour(current_pos[0], turn) # Perfect score is 410
            
                fin_move = calc_score(board, 0, True)
                print(f"bestmove {fin_move}", flush=True)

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

    

    