import tkinter as tk
from tkinter import messagebox, ttk
from game import DIFFICULTIES, Game, SelectResult
from leaderboard import Leaderboard
from player import validate_name
from PIL import Image, ImageOps, ImageTk

CARD_SIZE = 80

# ---------- colors ----------
BG = "#2B1B5E"       # deep purple background
PANEL = "#FFF8FF"    # light card / table surface
TEXT = "#FFFFFF"
INK = "#2B1B5E"      # dark text on light colors
PINK = "#FF5DA2"
YELLOW = "#FFD23F"
TEAL = "#2EE6C5"
BLUE = "#5BC0FF"
ORANGE = "#FF9F45"
GREEN = "#7BE86B"
LEVEL_COLORS = {"Easy": TEAL, "Medium": YELLOW, "Hard": PINK}
CARD_BACK = BLUE     # color of every hidden card
FONT = "Segoe UI"


class App(tk.Tk):
    """The main window. It shows one screen at a time."""

    def __init__(self):
        super().__init__()
        self.title("Memory Match")
        self.geometry("800x650")
        self.configure(bg=BG)
        self.setup_table_style()
        self.leaderboard = Leaderboard()
        self.screen = None
        self.timer_job = None
        self.delay_job = None
        self.show_menu()

    # ---------- helpers ----------
    def setup_table_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")  # "clam" allows custom colors
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL,
                        foreground=INK, rowheight=28, font=(FONT, 11))
        style.configure("Treeview.Heading", background=PINK, foreground=INK,
                        font=(FONT, 11, "bold"), relief="flat")
        style.map("Treeview.Heading", background=[("active", ORANGE)])
        style.map("Treeview", background=[("selected", BLUE)],
                  foreground=[("selected", INK)])

    def new_screen(self, title):
        """Cancel delayed actions, then show an empty screen."""
        self.cancel_jobs()
        if self.screen is not None:
            self.screen.destroy()
        self.screen = tk.Frame(self, bg=BG)
        self.screen.pack(expand=True)
        tk.Label(self.screen, text=title, bg=BG, fg=YELLOW,
                 font=(FONT, 28, "bold")).pack(pady=8)
        return self.screen

    def add_button(self, text, command, color=BLUE, parent=None,
                   side="top"):
        button = tk.Button(
            parent or self.screen, text=text, width=20, command=command,
            bg=color, fg=INK, activebackground=PANEL, activeforeground=INK,
            font=(FONT, 12, "bold"), relief="flat", bd=0, cursor="hand2",
            pady=4)
        button.pack(side=side, padx=6, pady=4)
        # Light up while the mouse is over the button.
        button.bind("<Enter>", lambda e: button.config(bg=PANEL))
        button.bind("<Leave>", lambda e: button.config(bg=color))

    def add_level_choice(self, parent, variable, command=None):
        """Colored toggle buttons for Easy / Medium / Hard."""
        row = tk.Frame(parent, bg=BG)
        row.pack(pady=10)
        for level in DIFFICULTIES:
            color = LEVEL_COLORS[level]
            tk.Radiobutton(
                row, text=level, value=level, variable=variable,
                command=command, indicatoron=False, width=9,
                bg=PANEL, fg=INK, selectcolor=color, activebackground=color,
                font=(FONT, 12, "bold"), relief="flat", offrelief="flat",
                bd=0, cursor="hand2", pady=4).pack(side="left", padx=5)

    def cancel_jobs(self):
        for job in (self.timer_job, self.delay_job):
            if job is not None:
                self.after_cancel(job)
        self.timer_job = self.delay_job = None

    def destroy(self):
        self.cancel_jobs()
        super().destroy()

    # ---------- menu and setup ----------
    def show_menu(self):
        self.new_screen("Memory Match")
        self.add_button("New Game", self.show_setup, GREEN)
        self.add_button("Leaderboard", self.show_leaderboard, YELLOW)
        self.add_button("Reset Leaderboard", self.reset_leaderboard, ORANGE)
        self.add_button("Exit", self.destroy, PINK)

    def reset_leaderboard(self):
        if not messagebox.askyesno(
                "Reset Leaderboard",
                "Delete all saved results? This cannot be undone."):
            return
        try:
            self.leaderboard.reset()
        except OSError:
            messagebox.showerror("Error", "Could not reset the leaderboard.")
            return
        messagebox.showinfo("Done", "The leaderboard is now empty.")

    def show_setup(self):
        screen = self.new_screen("New Game")
        tk.Label(screen, text="Player name", bg=BG, fg=TEXT,
                 font=(FONT, 12)).pack()
        self.name_entry = tk.Entry(
            screen, width=22, font=(FONT, 14), justify="center",
            bg=PANEL, fg=INK, relief="flat", highlightthickness=3,
            highlightbackground=BLUE, highlightcolor=PINK)
        self.name_entry.pack(pady=5, ipady=4)
        self.name_entry.focus()

        self.difficulty = tk.StringVar(value="Easy")
        self.add_level_choice(screen, self.difficulty)

        self.add_button("Start", self.start_game, GREEN)
        self.add_button("Main Menu", self.show_menu)

    def start_game(self):
        try:
            self.player_name = validate_name(self.name_entry.get())
        except ValueError as error:
            messagebox.showerror("Invalid name", str(error))
            return
        self.level = self.difficulty.get()
        self.show_game()

    # ---------- game ----------
    def show_game(self):
        rows, cols = DIFFICULTIES[self.level]
        try:
            self.game = Game(rows, cols)
        except ValueError as error:
            messagebox.showerror("Cannot start", str(error))
            return

        screen = self.new_screen(f"{self.level} level")

        # One colored box for each statistic.
        bar = tk.Frame(screen, bg=BG)
        bar.pack(pady=5)
        self.stat_labels = []
        for color in (BLUE, ORANGE, GREEN, PINK, YELLOW):
            label = tk.Label(bar, bg=color, fg=INK, width=12,
                             font=(FONT, 11, "bold"), pady=4)
            label.pack(side="left", padx=4)
            self.stat_labels.append(label)

        self.blank = tk.PhotoImage(width=CARD_SIZE, height=CARD_SIZE)
        self.images = {}
        self.buttons = []
        grid = tk.Frame(screen, bg=BG)
        grid.pack(pady=6)

        for position, card in enumerate(self.game.board.cards):
            self.images[card.value] = self.load_image(card.image_path)
            button = tk.Button(
                grid, compound="center", font=(FONT, 26, "bold"),
                fg=INK, activeforeground=INK, relief="flat", bd=0,
                highlightthickness=0, cursor="hand2",
                command=lambda p=position: self.click_card(p))
            button.grid(row=position // cols, column=position % cols,
                        padx=4, pady=4, ipadx=4, ipady=4)
            self.buttons.append(button)

        row = tk.Frame(screen, bg=BG)
        row.pack()
        self.add_button("Restart", self.show_game, ORANGE, row, "left")
        self.add_button("Main Menu", self.show_menu, BLUE, row, "left")
        self.refresh()
        self.update_timer()

    def load_image(self, path):
        """Fit the whole photo inside a square card."""
        image = Image.open(path).convert("RGBA")
        image = ImageOps.pad(image, (CARD_SIZE, CARD_SIZE),
                             color=(0, 0, 0, 0))
        return ImageTk.PhotoImage(image)

    def refresh(self):
        """Make the screen match the game state."""
        for button, card in zip(self.buttons, self.game.board.cards):
            if card.is_revealed:
                color = GREEN if card.is_matched else PANEL
                button.config(image=self.images[card.value], text="",
                              bg=color, activebackground=color)
            else:
                button.config(image=self.blank, text="?",
                              bg=CARD_BACK, activebackground=CARD_BACK)
        self.show_stats()

    def show_stats(self):
        texts = (
            f"Time: {self.game.elapsed_time()}s",
            f"Attempts: {self.game.attempts}",
            f"Matched: {self.game.matched_pairs}",
            f"Remaining: {self.game.remaining_pairs()}",
            f"Score: {self.game.score()}")
        for label, text in zip(self.stat_labels, texts):
            label.config(text=text)

    def update_timer(self):
        self.show_stats()
        if not self.game.is_game_over():
            self.timer_job = self.after(500, self.update_timer)

    def click_card(self, position):
        result = self.game.select_card(position)
        if result == SelectResult.IGNORED:
            return
        self.refresh()

        if result == SelectResult.MISMATCH:
            self.delay_job = self.after(800, self.hide_cards)
        elif self.game.is_game_over():
            record = self.game.result(self.player_name)
            self.save_result(record)
            self.delay_job = self.after(
                800, lambda: self.show_results(record))

    def hide_cards(self):
        self.delay_job = None
        self.game.hide_mismatched_cards()
        self.refresh()

    # ---------- results ----------
    def save_result(self, record):
        try:
            self.leaderboard.add(**record)
        except OSError:
            messagebox.showwarning("Not saved",
                                   "Could not save your result.")

    def show_results(self, record):
        screen = self.new_screen("Congratulations!")
        box = tk.Frame(screen, bg=PANEL, padx=40, pady=15)
        box.pack(pady=10)
        for key, value in record.items():
            tk.Label(box, text=f"{key.title()}: {value}", bg=PANEL, fg=INK,
                     font=(FONT, 15, "bold")).pack(pady=2)
        self.add_button("Play Again", self.show_game, GREEN)
        self.add_button("Main Menu", self.show_menu)

    def show_leaderboard(self):
        screen = self.new_screen("Leaderboard")

        choice = tk.StringVar(value="Easy")
        self.add_level_choice(
            screen, choice,
            lambda: self.fill_table(table, choice.get()))

        columns = ("Rank", "Player", "Attempts", "Time", "Score")
        table = ttk.Treeview(screen, columns=columns,
                             show="headings", height=10)
        for column in columns:
            table.heading(column, text=column)
            table.column(column, width=110, anchor="center")

        table.pack(pady=10)
        self.add_button("Main Menu", self.show_menu)
        self.fill_table(table, choice.get())

    def fill_table(self, table, level):
        """Show the ranked results for one difficulty."""
        table.delete(*table.get_children())
        for rank, r in enumerate(self.leaderboard.top(level), start=1):
            table.insert("", "end", values=(
                rank, r["name"], r["attempts"],
                f'{r["time"]}s', r["score"]))


if __name__ == "__main__":
    App().mainloop()