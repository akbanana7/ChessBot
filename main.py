import chess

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
    for move in fut_board.legal_moves:
        print(fut_board.san(move))
        fut_board.push(move)

        future_pos = break_fen(fut_board.fen())
        future_opp_score, future_my_score = calc_favour(future_pos[0], future_pos[1])

        my_comp_score = future_my_score - current_peice_score
        opp_comp_score = future_opp_score - opp_peice_score

        fin_score = my_comp_score - opp_comp_score

        next_best_score = calc_score(fut_board, current_depth + 1, not my_turn)
        print(next_best_score)

        if next_best_score != None:
            if my_turn == True:
                fin_score += int(next_best_score)
            else:
                fin_score -= int(next_best_score)
        print(fin_score)

        fut_board.pop()

        moves[fut_board.san(move)] = fin_score

    print(moves)
    return moves[max(moves, key=moves.get)] # Returns highest (MAX) move


if __name__ == "__main__":
    # board = chess.Board(str(input("Position (FEN)\n: ")))
    board = chess.Board("rnbqkbnr/ppp2ppp/3p4/4p3/2BP1B2/4PN2/PPP2PPP/RN1QK2R w KQkq - 0 1") 
    # board = chess.Board() # Blank board for test, usually e4/d4 are best moves

    if board.outcome() != None:
        raise Exception("Chess position is deemed ended")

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

    print(f"Turn: {turn}\nYour material score: {current_peice_score} ---- Opponent material score: {opp_peice_score}")

    print(list(board.legal_moves))

    print(calc_score(board, 0, True))