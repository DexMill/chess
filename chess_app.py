#!/usr/bin/env python3
"""
Chess App with Sprites and Move Evaluation
Play against Stockfish with visual feedback on move quality
"""

import pygame
import chess
import chess.engine
import sys
import os
import threading
from dataclasses import dataclass
from typing import Optional, List

# Constants
BOARD_SIZE = 512
SIDEBAR_WIDTH = 140
WIDTH = BOARD_SIZE + SIDEBAR_WIDTH  # Board + sidebar
HEIGHT = 612  # Extra space for move feedback
BOARD_HEIGHT = 512
DIMENSION = 8
SQ_SIZE = BOARD_HEIGHT // DIMENSION
MAX_FPS = 60  # Increased for smoother clock updates

# Colors
LIGHT_SQUARE = (238, 238, 210)
DARK_SQUARE = (118, 150, 86)
HIGHLIGHT = (186, 202, 68)
SELECTED = (246, 246, 105)
PIECE_WHITE = (255, 255, 255)
PIECE_BLACK = (60, 60, 60)
PIECE_OUTLINE = (0, 0, 0)

# Move evaluation colors
BRILLIANT_COLOR = (26, 188, 156)  # Turquoise
GREAT_COLOR = (84, 172, 210)      # Light blue
BEST_COLOR = (150, 200, 150)      # Light green
GOOD_COLOR = (150, 200, 150)      # Light green
INACCURACY_COLOR = (249, 168, 37) # Orange
MISTAKE_COLOR = (236, 112, 99)    # Light red
BLUNDER_COLOR = (203, 67, 53)     # Dark red


@dataclass
class MoveEvaluation:
    """Represents the evaluation of a move"""
    classification: str  # "brilliant", "great", "best", "good", "inaccuracy", "mistake", "blunder"
    centipawn_loss: int
    best_move: Optional[chess.Move]


def draw_piece_sprite(screen, piece_type, color, x, y, size):
    """Draw a chess piece using pygame shapes"""
    center_x = x + size // 2
    center_y = y + size // 2

    fill_color = PIECE_WHITE if color == chess.WHITE else PIECE_BLACK
    outline_color = PIECE_BLACK if color == chess.WHITE else PIECE_WHITE

    if piece_type == chess.PAWN:
        # Draw pawn as circle on top of small base
        pygame.draw.circle(screen, fill_color, (center_x, center_y - size // 8), size // 5)
        pygame.draw.circle(screen, outline_color, (center_x, center_y - size // 8), size // 5, 2)
        pygame.draw.rect(screen, fill_color, (center_x - size // 6, center_y, size // 3, size // 6))
        pygame.draw.rect(screen, outline_color, (center_x - size // 6, center_y, size // 3, size // 6), 2)

    elif piece_type == chess.KNIGHT:
        # Draw knight as L-shape
        points = [
            (center_x - size // 6, center_y + size // 6),
            (center_x - size // 6, center_y - size // 8),
            (center_x, center_y - size // 4),
            (center_x + size // 6, center_y - size // 8),
            (center_x + size // 6, center_y + size // 6),
        ]
        pygame.draw.polygon(screen, fill_color, points)
        pygame.draw.polygon(screen, outline_color, points, 2)

    elif piece_type == chess.BISHOP:
        # Draw bishop as diamond with circle on top
        pygame.draw.circle(screen, fill_color, (center_x, center_y - size // 5), size // 8)
        pygame.draw.circle(screen, outline_color, (center_x, center_y - size // 5), size // 8, 2)
        points = [
            (center_x, center_y - size // 6),
            (center_x - size // 6, center_y + size // 8),
            (center_x, center_y + size // 6),
            (center_x + size // 6, center_y + size // 8),
        ]
        pygame.draw.polygon(screen, fill_color, points)
        pygame.draw.polygon(screen, outline_color, points, 2)

    elif piece_type == chess.ROOK:
        # Draw rook as castle tower
        pygame.draw.rect(screen, fill_color, (center_x - size // 6, center_y - size // 6, size // 3, size // 3))
        pygame.draw.rect(screen, outline_color, (center_x - size // 6, center_y - size // 6, size // 3, size // 3), 2)
        # Battlements
        pygame.draw.rect(screen, fill_color, (center_x - size // 6, center_y - size // 5, size // 10, size // 10))
        pygame.draw.rect(screen, fill_color, (center_x + size // 15, center_y - size // 5, size // 10, size // 10))

    elif piece_type == chess.QUEEN:
        # Draw queen as crown
        pygame.draw.circle(screen, fill_color, (center_x, center_y), size // 5)
        pygame.draw.circle(screen, outline_color, (center_x, center_y), size // 5, 2)
        # Crown points
        for i in range(-1, 2):
            pygame.draw.circle(screen, fill_color, (center_x + i * size // 6, center_y - size // 6), size // 12)
            pygame.draw.circle(screen, outline_color, (center_x + i * size // 6, center_y - size // 6), size // 12, 2)

    elif piece_type == chess.KING:
        # Draw king as circle with cross on top
        pygame.draw.circle(screen, fill_color, (center_x, center_y + size // 12), size // 5)
        pygame.draw.circle(screen, outline_color, (center_x, center_y + size // 12), size // 5, 2)
        # Cross
        pygame.draw.rect(screen, fill_color, (center_x - size // 16, center_y - size // 4, size // 8, size // 3))
        pygame.draw.rect(screen, fill_color, (center_x - size // 8, center_y - size // 6, size // 4, size // 8))
        pygame.draw.rect(screen, outline_color, (center_x - size // 16, center_y - size // 4, size // 8, size // 3), 2)
        pygame.draw.rect(screen, outline_color, (center_x - size // 8, center_y - size // 6, size // 4, size // 8), 2)


def draw_board(screen):
    """Draw the chess board squares"""
    colors = [LIGHT_SQUARE, DARK_SQUARE]
    for row in range(DIMENSION):
        for col in range(DIMENSION):
            color = colors[(row + col) % 2]
            pygame.draw.rect(screen, color, pygame.Rect(col * SQ_SIZE, row * SQ_SIZE, SQ_SIZE, SQ_SIZE))


def draw_pieces(screen, board):
    """Draw chess pieces using sprites"""
    for row in range(DIMENSION):
        for col in range(DIMENSION):
            piece = board.piece_at(chess.square(col, 7 - row))
            if piece:
                x = col * SQ_SIZE
                y = row * SQ_SIZE
                draw_piece_sprite(screen, piece.piece_type, piece.color, x, y, SQ_SIZE)


def draw_game_state(screen, board, selected_square=None, valid_moves=None, last_move_eval=None, analysis_enabled=False, move_input="", input_error="", white_time=0, black_time=0, clock_enabled=False):
    """Draw the current game state"""
    draw_board(screen)

    # Highlight king if in check
    if board.is_check():
        king_square = board.king(board.turn)
        if king_square is not None:
            row, col = 7 - chess.square_rank(king_square), chess.square_file(king_square)
            # Draw red overlay on king square
            s = pygame.Surface((SQ_SIZE, SQ_SIZE))
            s.set_alpha(120)
            s.fill((220, 50, 50))  # Red
            screen.blit(s, (col * SQ_SIZE, row * SQ_SIZE))
            # Draw red border
            pygame.draw.rect(screen, (200, 0, 0), pygame.Rect(col * SQ_SIZE, row * SQ_SIZE, SQ_SIZE, SQ_SIZE), 4)

    # Highlight selected square
    if selected_square is not None:
        row, col = 7 - chess.square_rank(selected_square), chess.square_file(selected_square)
        pygame.draw.rect(screen, SELECTED, pygame.Rect(col * SQ_SIZE, row * SQ_SIZE, SQ_SIZE, SQ_SIZE))

    # Highlight valid moves
    if valid_moves:
        for move in valid_moves:
            to_square = move.to_square
            row, col = 7 - chess.square_rank(to_square), chess.square_file(to_square)
            s = pygame.Surface((SQ_SIZE, SQ_SIZE))
            s.set_alpha(100)
            s.fill(HIGHLIGHT)
            screen.blit(s, (col * SQ_SIZE, row * SQ_SIZE))

    draw_pieces(screen, board)

    # Draw move evaluation feedback
    if last_move_eval:
        draw_move_feedback(screen, last_move_eval)

    # Draw sidebar elements
    draw_sidebar(screen, white_time, black_time, board.turn == chess.WHITE, clock_enabled, analysis_enabled)

    # Draw move input box
    draw_move_input(screen, move_input, input_error)


def draw_move_feedback(screen, move_eval: MoveEvaluation):
    """Draw feedback about the last move (displayed on the board itself)"""
    font = pygame.font.Font(None, 28)
    small_font = pygame.font.Font(None, 18)

    # Choose color based on classification
    color_map = {
        "brilliant": BRILLIANT_COLOR,
        "great": GREAT_COLOR,
        "best": BEST_COLOR,
        "good": GOOD_COLOR,
        "inaccuracy": INACCURACY_COLOR,
        "mistake": MISTAKE_COLOR,
        "blunder": BLUNDER_COLOR
    }

    color = color_map.get(move_eval.classification, (150, 150, 150))

    # Draw classification text at bottom-left of board
    classification_text = move_eval.classification.upper()
    if move_eval.classification == "brilliant":
        classification_text = "!! BRILLIANT !!"
    elif move_eval.classification == "great":
        classification_text = "! GREAT !"

    # Draw background box
    text = font.render(classification_text, True, color)
    bg_rect = pygame.Rect(5, BOARD_HEIGHT - 55, text.get_width() + 10, 50)
    s = pygame.Surface((bg_rect.width, bg_rect.height))
    s.set_alpha(220)
    s.fill((240, 240, 240))
    screen.blit(s, (bg_rect.x, bg_rect.y))
    pygame.draw.rect(screen, color, bg_rect, 2)

    screen.blit(text, (10, BOARD_HEIGHT - 50))

    # Draw centipawn loss if applicable
    if move_eval.centipawn_loss > 0:
        loss_text = small_font.render(f"-{move_eval.centipawn_loss}cp", True, (100, 100, 100))
        screen.blit(loss_text, (10, BOARD_HEIGHT - 25))


def draw_sidebar(screen, white_time, black_time, is_white_turn, clock_enabled, analysis_enabled):
    """Draw sidebar with clocks and analysis indicator"""
    # Draw sidebar background
    sidebar_rect = pygame.Rect(BOARD_SIZE, 0, SIDEBAR_WIDTH, BOARD_HEIGHT)
    pygame.draw.rect(screen, (245, 245, 245), sidebar_rect)
    pygame.draw.line(screen, (180, 180, 180), (BOARD_SIZE, 0), (BOARD_SIZE, BOARD_HEIGHT), 2)

    font = pygame.font.Font(None, 32)
    small_font = pygame.font.Font(None, 18)

    # Format time as MM:SS
    def format_time(seconds):
        if seconds < 0:
            return "0:00"
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins}:{secs:02d}"

    sidebar_x = BOARD_SIZE + 10

    # Draw CPU clock (top)
    if clock_enabled:
        black_text = format_time(black_time)
        black_active = not is_white_turn
        black_color = (50, 150, 50) if black_active and black_time > 10 else (200, 50, 50) if black_time <= 10 else (100, 100, 100)

        black_bg = pygame.Rect(sidebar_x, 20, 120, 70)
        pygame.draw.rect(screen, (255, 255, 255), black_bg)
        pygame.draw.rect(screen, black_color, black_bg, 3 if black_active else 2)

        black_label = small_font.render("CPU", True, (80, 80, 80))
        black_time_text = font.render(black_text, True, black_color)
        screen.blit(black_label, (black_bg.x + 10, black_bg.y + 8))
        screen.blit(black_time_text, (black_bg.x + 10, black_bg.y + 30))

    # Draw analysis indicator (middle)
    analysis_y = 120 if clock_enabled else 20
    status = "ON" if analysis_enabled else "OFF"
    color = (50, 150, 50) if analysis_enabled else (150, 50, 50)

    analysis_bg = pygame.Rect(sidebar_x, analysis_y, 120, 60)
    pygame.draw.rect(screen, (255, 255, 255), analysis_bg)
    pygame.draw.rect(screen, color, analysis_bg, 2)

    analysis_label = small_font.render("Analysis", True, (80, 80, 80))
    status_text = font.render(status, True, color)
    screen.blit(analysis_label, (analysis_bg.x + 10, analysis_bg.y + 8))
    screen.blit(status_text, (analysis_bg.x + 25, analysis_bg.y + 28))

    hint_text = small_font.render("Press 'A'", True, (120, 120, 120))
    screen.blit(hint_text, (sidebar_x + 30, analysis_y + 48))

    # Draw YOU clock (bottom)
    if clock_enabled:
        white_text = format_time(white_time)
        white_active = is_white_turn
        white_color = (50, 150, 50) if white_active and white_time > 10 else (200, 50, 50) if white_time <= 10 else (100, 100, 100)

        white_bg = pygame.Rect(sidebar_x, BOARD_HEIGHT - 90, 120, 70)
        pygame.draw.rect(screen, (255, 255, 255), white_bg)
        pygame.draw.rect(screen, white_color, white_bg, 3 if white_active else 2)

        white_label = small_font.render("YOU", True, (80, 80, 80))
        white_time_text = font.render(white_text, True, white_color)
        screen.blit(white_label, (white_bg.x + 10, white_bg.y + 8))
        screen.blit(white_time_text, (white_bg.x + 10, white_bg.y + 30))

    # Draw clock control hint
    clock_y = BOARD_HEIGHT - 120 if not clock_enabled else BOARD_HEIGHT - 130
    clock_hint = small_font.render("Press 'C'", True, (120, 120, 120))
    clock_hint2 = small_font.render("for clock", True, (120, 120, 120))
    screen.blit(clock_hint, (sidebar_x + 30, clock_y))
    screen.blit(clock_hint2, (sidebar_x + 25, clock_y + 15))


def draw_move_input(screen, move_input, input_error):
    """Draw the move input box at the bottom"""
    # Clear the bottom area first
    pygame.draw.rect(screen, (240, 240, 240), (0, BOARD_HEIGHT, WIDTH, HEIGHT - BOARD_HEIGHT))

    font = pygame.font.Font(None, 28)
    small_font = pygame.font.Font(None, 20)

    # Draw prompt
    prompt_text = small_font.render("Type move (e.g. e4, nf3, o-o) - case insensitive:", True, (80, 80, 80))
    screen.blit(prompt_text, (10, BOARD_HEIGHT + 10))

    # Draw input box
    input_box = pygame.Rect(10, BOARD_HEIGHT + 35, BOARD_SIZE - 20, 35)  # Only as wide as board
    pygame.draw.rect(screen, (255, 255, 255), input_box)
    pygame.draw.rect(screen, (100, 100, 100), input_box, 2)

    # Draw input text
    input_text = font.render(move_input, True, (0, 0, 0))
    screen.blit(input_text, (input_box.x + 5, input_box.y + 5))

    # Draw cursor
    cursor_x = input_box.x + 5 + input_text.get_width()
    if pygame.time.get_ticks() % 1000 < 500:  # Blinking cursor
        pygame.draw.line(screen, (0, 0, 0), (cursor_x, input_box.y + 5), (cursor_x, input_box.y + input_box.height - 5), 2)

    # Draw error message if any
    if input_error:
        error_text = small_font.render(input_error, True, (200, 50, 50))
        screen.blit(error_text, (10, BOARD_HEIGHT + 75))


def get_square_under_mouse():
    """Get the chess square under the mouse cursor"""
    mouse_pos = pygame.mouse.get_pos()
    # Only consider clicks within the board area (not sidebar)
    if mouse_pos[0] >= BOARD_SIZE or mouse_pos[1] >= BOARD_HEIGHT:
        return None
    col = mouse_pos[0] // SQ_SIZE
    row = mouse_pos[1] // SQ_SIZE
    if row < 8 and col < 8:  # Make sure we're clicking on the board
        return chess.square(col, 7 - row)
    return None


def evaluate_move(engine, board, player_move: chess.Move) -> Optional[MoveEvaluation]:
    """Evaluate the quality of a player's move"""
    if not engine:
        return None

    try:
        # Get the position before the move
        board_before = board.copy()
        board_before.pop()  # Undo the move

        # Get best move and evaluation (using time limit for faster, more consistent performance)
        info = engine.analyse(board_before, chess.engine.Limit(time=0.3))
        best_move = info.get("pv", [None])[0] if "pv" in info else None
        eval_before = info.get("score", None)

        if not eval_before or not best_move:
            return None

        # Get evaluation after player's move
        info_after = engine.analyse(board, chess.engine.Limit(time=0.3))
        eval_after = info_after.get("score", None)

        if not eval_after:
            return None

        # Convert to centipawns from white's perspective
        score_before = eval_before.white().score(mate_score=10000)
        score_after = eval_after.white().score(mate_score=10000)

        # If it's black's move, we need to flip the perspective
        if not board_before.turn:  # Black just moved
            centipawn_loss = score_before - score_after
        else:  # White just moved
            centipawn_loss = score_after - score_before

        centipawn_loss = abs(centipawn_loss) if centipawn_loss else 0

        # Classify the move
        if player_move == best_move:
            # Check if it's a brilliant move (best move in a complex/tactical position)
            if len(list(board_before.legal_moves)) > 30 or board_before.is_check():
                classification = "brilliant"
            else:
                classification = "best"
        elif centipawn_loss <= 10:
            classification = "great"
        elif centipawn_loss <= 25:
            classification = "good"
        elif centipawn_loss <= 100:
            classification = "inaccuracy"
        elif centipawn_loss <= 200:
            classification = "mistake"
        else:
            classification = "blunder"

        return MoveEvaluation(
            classification=classification,
            centipawn_loss=centipawn_loss,
            best_move=best_move
        )

    except Exception as e:
        print(f"Error evaluating move: {e}")
        return None


def find_stockfish():
    """Try to find Stockfish executable"""
    possible_paths = [
        '/opt/homebrew/bin/stockfish',
        '/usr/local/bin/stockfish',
        '/usr/bin/stockfish',
        'stockfish',
    ]

    for path in possible_paths:
        if os.path.exists(path) or path == 'stockfish':
            return path
    return None


def main():
    """Main game loop"""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption('Chess vs Stockfish - with Move Analysis')
    clock = pygame.time.Clock()

    board = chess.Board()
    engine = None

    # Try to load Stockfish
    stockfish_path = find_stockfish()
    if stockfish_path:
        try:
            engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)
            engine.configure({"Skill Level": 10})  # Moderate difficulty
            print("Stockfish loaded successfully!")
            print("Move evaluation enabled!")
        except Exception as e:
            print(f"Could not load Stockfish: {e}")
            print("Install with: brew install stockfish")
    else:
        print("Stockfish not found. Install with: brew install stockfish")

    selected_square = None
    valid_moves = []
    running = True
    player_color = chess.WHITE
    last_move_eval = None
    analysis_enabled = False  # Start with analysis OFF to avoid lag
    stockfish_thinking = False  # Track if Stockfish is calculating
    board_lock = threading.Lock()  # Lock for thread-safe board access
    move_input = ""  # Text input for algebraic notation
    input_error = ""  # Error message for invalid moves
    error_timer = 0  # Timer to clear error messages

    # Chess clock variables
    clock_enabled = False
    time_control = 20  # Default: 5 minutes in seconds
    increment = 1 # Increment per move in seconds
    white_time = time_control
    black_time = time_control
    last_clock_update = pygame.time.get_ticks()
    game_over_by_time = False

    def stockfish_move_thread():
        """Calculate and make Stockfish's move in a separate thread"""
        nonlocal stockfish_thinking, black_time
        try:
            with board_lock:
                board_copy = board.copy()

            # Calculate move (this is the slow part, happens in background)
            result = engine.play(board_copy, chess.engine.Limit(time=0.5))

            # Apply the move to the actual board
            with board_lock:
                if not board.is_game_over() and board.turn != player_color:
                    board.push(result.move)
                    # Add increment if clock is enabled
                    if clock_enabled:
                        black_time += increment
        except Exception as e:
            print(f"Error in Stockfish move: {e}")
        finally:
            stockfish_thinking = False

    while running:
        # Update chess clock
        if clock_enabled and not board.is_game_over() and not game_over_by_time:
            current_time = pygame.time.get_ticks()
            elapsed = (current_time - last_clock_update) / 1000.0  # Convert to seconds
            last_clock_update = current_time

            # Decrease time for current player
            if board.turn == chess.WHITE and not stockfish_thinking:
                white_time -= elapsed
                if white_time <= 0:
                    white_time = 0
                    game_over_by_time = True
                    print("Time's up! You lost on time.")
            elif board.turn == chess.BLACK and stockfish_thinking:
                black_time -= elapsed
                if black_time <= 0:
                    black_time = 0
                    game_over_by_time = True
                    print("CPU ran out of time! You win!")

        # Clear error message after 3 seconds
        if input_error and pygame.time.get_ticks() - error_timer > 3000:
            input_error = ""

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_a and not move_input:  # Only toggle if not typing
                    # Toggle analysis
                    analysis_enabled = not analysis_enabled
                    print(f"Move analysis: {'ENABLED' if analysis_enabled else 'DISABLED'}")
                    if not analysis_enabled:
                        last_move_eval = None  # Clear feedback when turning off

                elif event.key == pygame.K_c and not move_input:  # Toggle clock
                    clock_enabled = not clock_enabled
                    if clock_enabled:
                        # Reset clock
                        white_time = time_control
                        black_time = time_control
                        last_clock_update = pygame.time.get_ticks()
                        game_over_by_time = False
                        print(f"Clock ENABLED: {time_control//60} minutes")
                    else:
                        print("Clock DISABLED")

                elif event.key == pygame.K_1 and not move_input and not clock_enabled:
                    time_control = 60  # 1 minute
                    print(f"Time control set to: 1 minute")

                elif event.key == pygame.K_3 and not move_input and not clock_enabled:
                    time_control = 180  # 3 minutes
                    print(f"Time control set to: 3 minutes")

                elif event.key == pygame.K_5 and not move_input and not clock_enabled:
                    time_control = 300  # 5 minutes
                    print(f"Time control set to: 5 minutes")

                elif event.key == pygame.K_0 and not move_input and not clock_enabled:
                    time_control = 600  # 10 minutes
                    print(f"Time control set to: 10 minutes")

                elif event.key == pygame.K_RETURN and move_input:
                    # Try to make a move from algebraic notation
                    if not stockfish_thinking and board.turn == player_color and not board.is_game_over():
                        with board_lock:
                            try:
                                # Parse SAN (Standard Algebraic Notation) - normalize for case-insensitive input
                                move_normalized = move_input.strip()

                                # Handle castling notation (convert o or 0 to O)
                                if 'o-o' in move_normalized.lower() or '0-0' in move_normalized:
                                    move_normalized = move_normalized.replace('o', 'O').replace('0', 'O')
                                else:
                                    # For regular moves, only uppercase piece indicators at the start
                                    # Piece letters: N, B, R, Q, K (not pawns)
                                    if len(move_normalized) > 0 and move_normalized[0].lower() in 'nbrqk':
                                        move_normalized = move_normalized[0].upper() + move_normalized[1:]

                                move = board.parse_san(move_normalized)
                                board.push(move)

                                # Add increment if clock is enabled
                                if clock_enabled:
                                    white_time += increment

                                # Evaluate the move only if analysis is enabled
                                if engine and analysis_enabled:
                                    last_move_eval = evaluate_move(engine, board, move)
                                elif not analysis_enabled:
                                    last_move_eval = None

                                # Clear selection and input
                                selected_square = None
                                valid_moves = []
                                print(f"Move made: {move.uci()} (from input: {move_input})")
                                move_input = ""
                                input_error = ""

                            except (ValueError, chess.IllegalMoveError, chess.InvalidMoveError) as e:
                                input_error = f"Invalid move: {move_input}"
                                error_timer = pygame.time.get_ticks()
                                print(f"Invalid move: {move_input}")

                elif event.key == pygame.K_BACKSPACE:
                    # Delete last character
                    move_input = move_input[:-1]
                    input_error = ""

                elif event.key == pygame.K_ESCAPE:
                    # Clear input
                    move_input = ""
                    input_error = ""
                    selected_square = None
                    valid_moves = []

                elif event.unicode and board.turn == player_color:
                    # Add character to input (letters, numbers, symbols for moves)
                    if len(move_input) < 10:  # Limit input length
                        move_input += event.unicode
                        input_error = ""

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if not stockfish_thinking and board.turn == player_color and not board.is_game_over():
                    square = get_square_under_mouse()
                    if square is None:
                        continue

                    with board_lock:
                        piece = board.piece_at(square)

                        if selected_square is None:
                            # Select a piece
                            if piece and piece.color == player_color:
                                selected_square = square
                                valid_moves = [move for move in board.legal_moves if move.from_square == square]
                        else:
                            # Try to make a move
                            move = chess.Move(selected_square, square)

                            # Check for pawn promotion
                            if board.piece_at(selected_square).piece_type == chess.PAWN:
                                if chess.square_rank(square) in [0, 7]:
                                    move = chess.Move(selected_square, square, promotion=chess.QUEEN)

                            if move in board.legal_moves:
                                board.push(move)

                                # Add increment if clock is enabled
                                if clock_enabled:
                                    white_time += increment

                                # Evaluate the move only if analysis is enabled
                                if engine and analysis_enabled:
                                    last_move_eval = evaluate_move(engine, board, move)
                                elif not analysis_enabled:
                                    last_move_eval = None

                                selected_square = None
                                valid_moves = []
                            else:
                                # Try selecting a new piece
                                if piece and piece.color == player_color:
                                    selected_square = square
                                    valid_moves = [move for move in board.legal_moves if move.from_square == square]
                                else:
                                    selected_square = None
                                    valid_moves = []

        # Stockfish's turn - start calculation in background thread
        if engine and not stockfish_thinking and board.turn != player_color and not board.is_game_over():
            stockfish_thinking = True
            thread = threading.Thread(target=stockfish_move_thread, daemon=True)
            thread.start()

        # Draw everything (continues even while Stockfish is thinking)
        with board_lock:
            draw_game_state(screen, board, selected_square, valid_moves, last_move_eval, analysis_enabled, move_input, input_error, white_time, black_time, clock_enabled)

        # Display game over message
        with board_lock:
            if board.is_game_over() or game_over_by_time:
                font = pygame.font.Font(None, 48)

                if game_over_by_time:
                    result_text = "Time's Up!" if white_time <= 0 else "CPU Out of Time!"
                else:
                    result_text = "Checkmate!" if board.is_checkmate() else \
                                 "Stalemate!" if board.is_stalemate() else "Game Over!"

                text = font.render(result_text, True, (255, 0, 0))
                text_rect = text.get_rect(center=(BOARD_SIZE // 2, BOARD_HEIGHT // 2))

                # Draw semi-transparent background over board only
                s = pygame.Surface((BOARD_SIZE, BOARD_HEIGHT))
                s.set_alpha(200)
                s.fill((255, 255, 255))
                screen.blit(s, (0, 0))
                screen.blit(text, text_rect)

        pygame.display.flip()
        clock.tick(MAX_FPS)

    if engine:
        engine.quit()
    pygame.quit()


if __name__ == "__main__":
    main()
