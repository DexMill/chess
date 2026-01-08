# Chess vs Stockfish - Learning Edition

A desktop chess application to help you learn chess by playing against Stockfish with real-time move analysis and visual feedback.

## Setup

1. **Install Python dependencies:**

   ```bash
   pip3 install -r requirements.txt
   ```

2. **Install Stockfish:**

   ```bash
   brew install stockfish
   ```

3. **Chess piece images:**
   The `Assets` folder contains all chess piece PNG images. These are automatically loaded when you run the app.

## How to Play

Run the application:

```bash
python3 chess_app.py
```

- You play as **White** (bottom of the board)
- Stockfish plays as **Black**

**Two ways to make moves:**

1. **Click to move**: Click a piece to select it (highlights yellow), then click destination
2. **Type moves**: Use algebraic notation in the input box at the bottom (**case insensitive**)
   - Examples: `e4`, `nf3` or `Nf3`, `qxd5` or `Qxd5`, `o-o` or `O-O` (castle kingside), `0-0-0` (queenside)
   - Press Enter to make the move
   - Press Escape to clear input

- After each move (with analysis ON), you'll see instant feedback on move quality

## Move Evaluation System

**Press 'A' to toggle move analysis ON/OFF**

When enabled, the app analyzes every move you make and provides feedback:

- **!! BRILLIANT !!** - Best move in a complex/tactical position (Turquoise)
- **! GREAT !** - Within 10 centipawns of best move (Light Blue)
- **BEST** - The optimal move according to Stockfish (Green)
- **GOOD** - Within 25 centipawns of best move (Green)
- **INACCURACY** - 25-100 centipawn loss (Orange)
- **MISTAKE** - 100-200 centipawn loss (Light Red)
- **BLUNDER** - 200+ centipawn loss (Red)

The feedback appears below the board showing the move classification and centipawn loss.

**Note:** Analysis starts OFF by default. Each analysis takes about 0.6 seconds. Toggle it on when you want feedback, off when you want to play faster.

## Difficulty

The app is currently set to Skill Level 10 (out of 20) for moderate difficulty. You can adjust this in the code at line 430:

```python
engine.configure({"Skill Level": 10})  # Change this number (0-20)
```

- 0-5: Beginner
- 6-10: Intermediate
- 11-15: Advanced
- 16-20: Expert/Master level

## Chess Clock (Time Controls)

Practice playing under time pressure! Configure time before enabling the clock.

**Time Controls** (press when clock is OFF):

- **'1' key**: Set 1 minute per side
- **'3' key**: Set 3 minutes per side
- **'5' key**: Set 5 minutes per side (default)
- **'0' key**: Set 10 minutes per side

**Clock Control:**

- **'L' key**: Toggle clock ON/OFF (resets time when enabled)

When the clock runs out, you lose on time!

## Controls

- **Click**: Select and move pieces
- **Type + Enter**: Enter moves using algebraic notation (e.g., e4, Nf3, O-O)
- **Backspace**: Delete characters from move input
- **Escape**: Clear move input and selection
- **'A' key**: Toggle move analysis ON/OFF (only when not typing)
- **'L' key**: Toggle chess clock ON/OFF
- **'1/3/5/0' keys**: Set time control (when clock is off)
- **Close window**: Exit the game

## Features

- **High-quality piece images** - Professional chess piece graphics from PNG assets
- **Dual input modes** - Click-to-move OR type moves using standard algebraic notation
- **Case-insensitive notation** - Type moves like e4, nf3, qxd5, o-o with instant validation
- **Chess clock** - Configurable time controls (1, 3, 5, or 10 minutes) for timed games
- **Live clock display** - Real-time countdown for both players with visual indicators
- **Toggle-able move analysis** - Press 'A' to turn analysis on/off for performance
- **Real-time move analysis** - Stockfish evaluates every move when enabled (~0.6s per move)
- **Visual feedback** - Color-coded move quality (brilliant, great, good, inaccuracy, mistake, blunder)
- **Centipawn loss tracking** - See exactly how much worse your move was compared to the best move
- **Non-blocking AI** - Game stays responsive while Stockfish thinks
- **Legal move validation** - Only valid moves are allowed
- **Move highlighting** - Selected pieces and valid moves are highlighted
- **Game over detection** - Checkmate, stalemate, and timeout detection
- **Adjustable difficulty** - 21 skill levels from beginner to master

## Learning Tips

1. **Start at lower difficulty** - Begin at Skill Level 5-8 to build fundamentals
2. **Pay attention to feedback** - Try to minimize inaccuracies and mistakes
3. **Aim for "Best" or "Great"** moves consistently
4. **Learn from blunders** - When you make a mistake, think about why it was bad
5. **Practice with time pressure** - Start with 10 minutes, work down to 3 or 1 minute blitz
6. **Use both input methods** - Click for visualization, notation for speed
7. **Increase difficulty gradually** - Move up skill levels as you improve
