# Python Wordle & Constraint Solver

A full-featured desktop Wordle clone built in Python and Tkinter, powered by a two-list dictionary (~2,300 answers, 12,000+ valid guesses) and a built-in mathematical hint engine.

## Features
* **Two-Pass Duplicate Letter Engine:** Accurately evaluates Green, Yellow, and Grey tiles without double-counting repeated letters.
* **Constraint-Filtering Hint Solver:** Narrows down remaining candidate words after every turn by testing which words produce identical feedback patterns, then ranks top suggestions by unique letter frequency.
* **Custom Dark-Mode Tkinter GUI:** Features animated tile reveals (`root.after`), synced physical and on-screen QWERTY keyboards, and session guess distribution stats.

## How to Run
1. Make sure `Wordle_Answers.txt` and `Wordle_List.txt` are in the same folder as `wordle_gui.py`.
2. Run the application:
   ```bash
   python3 wordle_gui.py
   ```

