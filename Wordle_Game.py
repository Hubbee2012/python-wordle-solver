import random
import tkinter as tk
from tkinter import messagebox

with open("Wordle_Answers.txt", "r", encoding="utf-8") as f:
    answers = [line.strip().lower() for line in f if len(line.strip()) == 5]

with open("Wordle_List.txt", "r", encoding="utf-8") as f:
    valid_guesses = {line.strip().lower() for line in f if len(line.strip()) == 5}

valid_guesses.update(answers)

BG_COLOR = "#121213"
TILE_EMPTY_BG = "#121213"
TILE_BORDER = "#3a3a3c"
TILE_ACTIVE_BORDER = "#565758"

COLORS = {
    "GREEN": ("#538d4e", "#ffffff"),
    "YELLOW": ("#b59f3b", "#ffffff"),
    "GREY": ("#3a3a3c", "#ffffff"),
    "UNUSED": ("#818384", "#ffffff"),
    "ACTION": ("#565758", "#ffffff")
}

PRIORITY = {"UNUSED": 0, "GREY": 1, "YELLOW": 2, "GREEN": 3}

def check_guess(guess, secret):
    secret_chars = list(secret)
    result = ["GREY"] * 5
    for i in range(5):
        if guess[i] == secret_chars[i]:
            result[i] = "GREEN"
            secret_chars[i] = None
    for i in range(5):
        if result[i] != "GREEN" and guess[i] in secret_chars:
            result[i] = "YELLOW"
            secret_chars[secret_chars.index(guess[i])] = None
    return result

def get_hints(candidates):
    letter_counts = {}
    for word in candidates:
        for ch in word:
            letter_counts[ch] = letter_counts.get(ch, 0) + 1
    scored = sorted(
        candidates,
        key=lambda w: sum(letter_counts[c] for c in set(w)),
        reverse=True
    )
    return scored[:3]

class WordleGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Wordle")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        self.stats = {
            "played": 0,
            "won": 0,
            "streak": 0,
            "max_streak": 0,
            "distribution": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0}
        }

        self.build_ui()
        self.root.bind("<Key>", self.on_physical_key)
        self.new_game()

    def make_flat_button(self, parent, text, width, height, bg, fg, font, command):
        lbl = tk.Label(
            parent, text=text, width=width, height=height,
            bg=bg, fg=fg, font=font, cursor="hand2"
        )
        lbl.bind("<Button-1>", lambda e: command())
        return lbl

    def build_ui(self):
        header = tk.Frame(self.root, bg=BG_COLOR, pady=12)
        header.pack(fill="x", padx=20)

        hint_btn = self.make_flat_button(
            header, "Hint", 6, 1, "#272729", "#ffffff",
            ("Helvetica", 11, "bold"), self.show_hint
        )
        hint_btn.pack(side="left", ipady=4)

        tk.Label(
            header, text="WORDLE", bg=BG_COLOR, fg="#ffffff",
            font=("Helvetica", 22, "bold")
        ).pack(side="left", expand=True)

        stats_btn = self.make_flat_button(
            header, "Stats", 6, 1, "#272729", "#ffffff",
            ("Helvetica", 11, "bold"), self.show_stats_popup
        )
        stats_btn.pack(side="right", ipady=4)

        tk.Frame(self.root, bg=TILE_BORDER, height=1).pack(fill="x")

        self.status_label = tk.Label(
            self.root, text="", bg=BG_COLOR, fg="#d7dadc",
            font=("Helvetica", 12, "bold"), height=2
        )
        self.status_label.pack()

        board_frame = tk.Frame(self.root, bg=BG_COLOR, pady=6)
        board_frame.pack()

        self.tiles = []
        for r in range(6):
            row_tiles = []
            for c in range(5):
                lbl = tk.Label(
                    board_frame, text="", width=4, height=2,
                    bg=TILE_EMPTY_BG, fg="#ffffff",
                    font=("Helvetica", 20, "bold"),
                    highlightbackground=TILE_BORDER,
                    highlightthickness=2
                )
                lbl.grid(row=r, column=c, padx=3, pady=3)
                row_tiles.append(lbl)
            self.tiles.append(row_tiles)

        kb_frame = tk.Frame(self.root, bg=BG_COLOR, pady=14, padx=12)
        kb_frame.pack()

        self.key_buttons = {}
        rows = [
            ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
            ["A", "S", "D", "F", "G", "H", "J", "K", "L"],
            ["ENTER", "Z", "X", "C", "V", "B", "N", "M", "⌫"]
        ]

        for row in rows:
            row_frame = tk.Frame(kb_frame, bg=BG_COLOR)
            row_frame.pack(pady=3)
            for key in row:
                is_action = key in ("ENTER", "⌫")
                width = 6 if is_action else 3
                bg, fg = COLORS["ACTION"] if is_action else COLORS["UNUSED"]
                btn = self.make_flat_button(
                    row_frame, key, width, 2, bg, fg,
                    ("Helvetica", 11, "bold"),
                    lambda k=key: self.handle_input(k)
                )
                btn.pack(side="left", padx=2)
                if not is_action:
                    self.key_buttons[key.lower()] = btn

    def new_game(self):
        self.secret_word = random.choice(answers)
        self.possible_answers = answers.copy()
        self.key_states = {ch: "UNUSED" for ch in "abcdefghijklmnopqrstuvwxyz"}
        self.current_row = 0
        self.current_guess = ""
        self.game_over = False
        self.animating = False
        self.status_label.config(text="Type or click letters to guess")

        for r in range(6):
            for c in range(5):
                self.tiles[r][c].config(
                    text="", bg=TILE_EMPTY_BG, fg="#ffffff",
                    highlightbackground=TILE_BORDER
                )

        bg, fg = COLORS["UNUSED"]
        for btn in self.key_buttons.values():
            btn.config(bg=bg, fg=fg)

    def on_physical_key(self, event):
        if event.keysym == "Return":
            self.handle_input("ENTER")
        elif event.keysym == "BackSpace":
            self.handle_input("⌫")
        elif event.char and event.char.isalpha() and len(event.char) == 1:
            self.handle_input(event.char.upper())

    def handle_input(self, key):
        if self.game_over or self.animating:
            return

        if key == "⌫":
            if self.current_guess:
                self.current_guess = self.current_guess[:-1]
                col = len(self.current_guess)
                self.tiles[self.current_row][col].config(
                    text="", highlightbackground=TILE_BORDER
                )
        elif key == "ENTER":
            self.submit_guess()
        elif len(key) == 1 and len(self.current_guess) < 5:
            col = len(self.current_guess)
            self.current_guess += key.lower()
            self.tiles[self.current_row][col].config(
                text=key.upper(), fg="#ffffff",
                highlightbackground=TILE_ACTIVE_BORDER
            )

    def submit_guess(self):
        if len(self.current_guess) != 5:
            self.set_status("Not enough letters")
            return
        if self.current_guess not in valid_guesses:
            self.set_status("Not in word list")
            return

        guess = self.current_guess
        feedback = check_guess(guess, self.secret_word)
        self.animating = True
        self.reveal_tile(0, guess, feedback)

    def reveal_tile(self, col, guess, feedback):
        if col < 5:
            tile = self.tiles[self.current_row][col]
            bg, fg = COLORS[feedback[col]]
            tile.config(font=("Helvetica", 23, "bold"), bg=bg, fg=fg, highlightbackground=bg)
            self.root.after(90, lambda: tile.config(font=("Helvetica", 20, "bold")))
            self.root.after(140, lambda: self.reveal_tile(col + 1, guess, feedback))
        else:
            self.finish_turn(guess, feedback)

    def finish_turn(self, guess, feedback):
        for c in range(5):
            letter = guess[c]
            status = feedback[c]
            if PRIORITY[status] > PRIORITY[self.key_states[letter]]:
                self.key_states[letter] = status
                bg, fg = COLORS[status]
                self.key_buttons[letter].config(bg=bg, fg=fg)

        self.possible_answers = [
            w for w in self.possible_answers if check_guess(guess, w) == feedback
        ]
        self.animating = False

        if guess == self.secret_word:
            guesses_used = self.current_row + 1
            self.stats["played"] += 1
            self.stats["won"] += 1
            self.stats["streak"] += 1
            self.stats["max_streak"] = max(self.stats["max_streak"], self.stats["streak"])
            self.stats["distribution"][guesses_used] += 1
            self.game_over = True
            self.set_status(f"Splendid! Solved in {guesses_used}/6")
            self.root.after(500, lambda: self.show_stats_popup(end_of_round=True))
            return

        self.current_row += 1
        self.current_guess = ""

        if self.current_row == 6:
            self.stats["played"] += 1
            self.stats["streak"] = 0
            self.game_over = True
            self.set_status(f"The word was {self.secret_word.upper()}")
            self.root.after(500, lambda: self.show_stats_popup(end_of_round=True))

    def set_status(self, message):
        self.status_label.config(text=message)

    def show_hint(self):
        if self.game_over or self.animating:
            return
        top_words = ", ".join(w.upper() for w in get_hints(self.possible_answers))
        self.set_status(f"{len(self.possible_answers)} left • Try: {top_words}")

    def show_stats_popup(self, end_of_round=False):
        win_pct = round((self.stats["won"] / self.stats["played"]) * 100) if self.stats["played"] else 0
        lines = [
            f"Played: {self.stats['played']}   |   Win %: {win_pct}%",
            f"Current Streak: {self.stats['streak']}   |   Max Streak: {self.stats['max_streak']}",
            "",
            "GUESS DISTRIBUTION"
        ]
        for g in range(1, 7):
            count = self.stats["distribution"][g]
            bar = "🟩" * count if count > 0 else "▫️"
            lines.append(f"{g}: {bar} ({count})")

        summary = "\n".join(lines)

        if end_of_round:
            play_again = messagebox.askyesno("Round Over", summary + "\n\nPlay another word?")
            if play_again:
                self.new_game()
        else:
            messagebox.showinfo("Session Statistics", summary)


if __name__ == "__main__":
    root = tk.Tk()
    app = WordleGUI(root)
    root.mainloop()