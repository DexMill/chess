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

## How to Play

Run the application:
```bash
python3 chess_app.py
```

- You play as **White** (bottom of the board)
- Stockfish plays as **Black**
- Click a piece to select it (it will highlight in yellow)
- Valid moves will be highlighted in green
- Click a highlighted square to move
- After each move, you'll see instant feedback on move quality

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

The app is currently set to Skill Level 10 (out of 20) for moderate difficulty. You can adjust this in the code at line 310:

```python
engine.configure({"Skill Level": 10})  # Change this number (0-20)
```

- 0-5: Beginner
- 6-10: Intermediate
- 11-15: Advanced
- 16-20: Expert/Master level

## Controls

- **Click**: Select and move pieces
- **'A' key**: Toggle move analysis ON/OFF
- **Close window**: Exit the game

## Features

- **Custom piece sprites** - Hand-drawn chess pieces using pygame graphics
- **Toggle-able move analysis** - Press 'A' to turn analysis on/off for performance
- **Real-time move analysis** - Stockfish evaluates every move when enabled (~0.6s per move)
- **Visual feedback** - Color-coded move quality (brilliant, great, good, inaccuracy, mistake, blunder)
- **Centipawn loss tracking** - See exactly how much worse your move was compared to the best move
- **Click-to-move interface** - Easy piece selection and movement
- **Legal move validation** - Only valid moves are allowed
- **Move highlighting** - Selected pieces and valid moves are highlighted
- **Game over detection** - Checkmate and stalemate detection
- **Adjustable difficulty** - 21 skill levels from beginner to master

## Learning Tips

1. **Start at lower difficulty** - Begin at Skill Level 5-8 to build fundamentals
2. **Pay attention to feedback** - Try to minimize inaccuracies and mistakes
3. **Aim for "Best" or "Great"** moves consistently
4. **Learn from blunders** - When you make a mistake, think about why it was bad
5. **Increase difficulty gradually** - Move up skill levels as you improve
