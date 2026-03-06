import tkinter as tk
from tkinter import messagebox
import random
import time


WORD_BANKS = {
    "Normal": [
        "apple",
        "banana",
        "keyboard",
        "window",
        "orange",
        "school",
        "python",
        "garden",
        "monitor",
        "laptop",
        "coffee",
        "speaker",
        "planet",
        "notebook",
        "camera"
    ],
    "Hard": [
        "binary search",
        "linked list",
        "cloud storage",
        "machine learning",
        "data structure",
        "object oriented",
        "neural network",
        "computer vision",
        "operating system",
        "database design",
        "software engineer",
        "network security"
    ],
    "Nightmare": [
        "Practice makes perfect.",
        "Accuracy is more important than speed.",
        "Never stop learning new things.",
        "Typing fast is useful for programmers.",
        "Consistency beats intensity over time.",
        "Debugging is part of software development.",
        "The quick brown fox jumps over the lazy dog.",
        "A good user interface improves the experience."
    ]
}

TIME_LIMITS = {
    "Normal": 8,
    "Hard": 12,
    "Nightmare": 18
}

DIFF_COLORS = {
    "Normal": "#f4c542",
    "Hard": "#ff8c42",
    "Nightmare": "#ff4d6d"
}


class TypingGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Speed Typing Challenge")
        self.root.geometry("900x700")
        self.root.minsize(860, 650)
        self.root.configure(bg="#efe9d8")

        self.selected_difficulty = "Normal"
        self.total_rounds = 5
        self.current_round = 0
        self.score = 0
        self.game_active = False

        self.current_text = ""
        self.remaining_time = 0
        self.timer_job = None

        self.total_chars_typed = 0
        self.total_correct_chars = 0
        self.global_start_time = None
        self.global_end_time = None

        self.used_questions = []

        self.build_ui()
        self.update_difficulty_buttons()

    def build_ui(self):
        title = tk.Label(
            self.root,
            text="Speed Typing Challenge",
            font=("Arial", 28, "bold"),
            bg="#efe9d8",
            fg="#1f2937"
        )
        title.pack(pady=(20, 10))

        top_frame = tk.Frame(self.root, bg="#efe9d8")
        top_frame.pack(pady=8)

        rounds_label = tk.Label(
            top_frame,
            text="Rounds:",
            font=("Arial", 16, "bold"),
            bg="#efe9d8",
            fg="#1f2937"
        )
        rounds_label.grid(row=0, column=0, padx=(0, 10))

        self.round_entry = tk.Entry(
            top_frame,
            width=6,
            justify="center",
            font=("Arial", 16, "bold"),
            bg="#1f2937",
            fg="white",
            insertbackground="white",
            relief="flat"
        )
        self.round_entry.grid(row=0, column=1, padx=(0, 20))
        self.round_entry.insert(0, "5")

        diff_frame = tk.Frame(self.root, bg="#efe9d8")
        diff_frame.pack(pady=8)

        self.diff_buttons = {}
        for i, diff in enumerate(["Normal", "Hard", "Nightmare"]):
            btn = tk.Button(
                diff_frame,
                text=diff,
                font=("Arial", 14, "bold"),
                width=12,
                bd=0,
                relief="flat",
                cursor="hand2",
                command=lambda d=diff: self.set_difficulty(d)
            )
            btn.grid(row=0, column=i, padx=10)
            self.add_hover_effect(btn)
            self.diff_buttons[diff] = btn

        self.start_btn = tk.Button(
            self.root,
            text="Start Game",
            font=("Arial", 18, "bold"),
            width=14,
            bg="#ffffff",
            fg="#111827",
            relief="raised",
            bd=3,
            cursor="hand2",
            command=self.start_game
        )
        self.start_btn.pack(pady=12)
        self.add_hover_effect(self.start_btn, hover_bg="#dbeafe", normal_bg="#ffffff")

        info_frame = tk.Frame(self.root, bg="#efe9d8")
        info_frame.pack(pady=10)

        self.round_label = tk.Label(
            info_frame,
            text="Round: 0 / 0",
            font=("Arial", 14, "bold"),
            bg="#efe9d8",
            fg="#1f2937"
        )
        self.round_label.grid(row=0, column=0, padx=20)

        self.timer_label = tk.Label(
            info_frame,
            text="Time Left: 0.0s",
            font=("Arial", 14, "bold"),
            bg="#efe9d8",
            fg="#b91c1c"
        )
        self.timer_label.grid(row=0, column=1, padx=20)

        self.wpm_live_label = tk.Label(
            info_frame,
            text="Live WPM: 0",
            font=("Arial", 14, "bold"),
            bg="#efe9d8",
            fg="#065f46"
        )
        self.wpm_live_label.grid(row=0, column=2, padx=20)

        self.score_label = tk.Label(
            self.root,
            text="Score: 0",
            font=("Arial", 15, "bold"),
            bg="#efe9d8",
            fg="#1f2937"
        )
        self.score_label.pack(pady=(5, 8))

        self.progress_outer = tk.Frame(
            self.root,
            width=600,
            height=24,
            bg="#cbd5e1",
            highlightthickness=0
        )
        self.progress_outer.pack(pady=(4, 14))
        self.progress_outer.pack_propagate(False)

        self.progress_inner = tk.Frame(
            self.progress_outer,
            width=600,
            height=24,
            bg="#22c55e"
        )
        self.progress_inner.pack(side="left", fill="y")

        self.end_banner = tk.Label(
            self.root,
            text="",
            font=("Arial", 20, "bold"),
            fg="white",
            bg="#22c55e",
            width=36,
            height=2,
            relief="flat"
        )

        self.display_frame = tk.Frame(
            self.root,
            bg="#243b53",
            bd=0,
            relief="flat"
        )
        self.display_frame.pack(pady=10, padx=25, fill="both", expand=False)

        self.target_text = tk.Text(
            self.display_frame,
            height=4,
            width=42,
            font=("Courier New", 24, "bold"),
            wrap="word",
            bg="#243b53",
            fg="white",
            bd=0,
            relief="flat",
            padx=20,
            pady=25
        )
        self.target_text.pack(padx=10, pady=10)
        self.target_text.config(state="disabled")

        self.target_text.tag_config("correct", foreground="#22c55e")
        self.target_text.tag_config("wrong", foreground="#ef4444")
        self.target_text.tag_config("remaining", foreground="#e5e7eb")

        self.entry = tk.Entry(
            self.root,
            font=("Courier New", 22, "bold"),
            width=32,
            justify="center",
            bg="#111827",
            fg="white",
            insertbackground="white",
            relief="solid",
            bd=2
        )
        self.entry.pack(pady=18)
        self.entry.bind("<KeyRelease>", self.on_typing)
        self.entry.config(state="disabled")

        self.feedback_label = tk.Label(
            self.root,
            text="Press Start Game to begin",
            font=("Arial", 15, "bold"),
            bg="#efe9d8",
            fg="#374151"
        )
        self.feedback_label.pack(pady=10)

        self.result_frame = tk.Frame(self.root, bg="#efe9d8")
        self.result_frame.pack(pady=12)

        self.result_title = tk.Label(
            self.result_frame,
            text="",
            font=("Arial", 28, "bold"),
            bg="#efe9d8",
            fg="#1f2937"
        )
        self.result_title.pack()

        self.result_detail = tk.Label(
            self.result_frame,
            text="",
            font=("Arial", 18, "bold"),
            bg="#efe9d8",
            fg="#16a34a",
            justify="center"
        )
        self.result_detail.pack(pady=8)

        self.restart_btn = tk.Button(
            self.result_frame,
            text="Play Again",
            font=("Arial", 15, "bold"),
            width=12,
            bg="#ffffff",
            fg="#111827",
            relief="raised",
            bd=3,
            cursor="hand2",
            command=self.reset_to_menu
        )
        self.add_hover_effect(self.restart_btn, hover_bg="#dcfce7", normal_bg="#ffffff")

    def add_hover_effect(self, widget, hover_bg="#e5e7eb", normal_bg=None):
        if normal_bg is None:
            try:
                normal_bg = widget.cget("bg")
            except Exception:
                normal_bg = "#ffffff"

        def on_enter(_):
            try:
                widget.config(bg=hover_bg)
            except Exception:
                pass

        def on_leave(_):
            try:
                widget.config(bg=normal_bg)
            except Exception:
                pass

        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    def set_difficulty(self, difficulty):
        if self.game_active:
            return
        self.selected_difficulty = difficulty
        self.update_difficulty_buttons()

    def update_difficulty_buttons(self):
        for diff, btn in self.diff_buttons.items():
            if diff == self.selected_difficulty:
                btn.config(
                    bg=DIFF_COLORS[diff],
                    fg="white",
                    relief="sunken",
                    bd=3
                )
            else:
                btn.config(
                    bg="white",
                    fg="#111827",
                    relief="raised",
                    bd=2
                )

    def start_game(self):
        if self.game_active:
            return

        rounds_text = self.round_entry.get().strip()
        if not rounds_text.isdigit():
            messagebox.showerror("錯誤", "回合數必須是正整數。")
            return

        rounds = int(rounds_text)
        if rounds <= 0:
            messagebox.showerror("錯誤", "回合數必須大於 0。")
            return

        if rounds > 50:
            messagebox.showerror("錯誤", "回合數太多了，建議不要超過 50。")
            return

        question_bank = WORD_BANKS[self.selected_difficulty]
        if len(question_bank) == 0:
            messagebox.showerror("錯誤", "題庫是空的。")
            return

        self.total_rounds = rounds
        self.current_round = 0
        self.score = 0
        self.total_chars_typed = 0
        self.total_correct_chars = 0
        self.used_questions = []
        self.game_active = True

        self.global_start_time = time.time()
        self.global_end_time = None

        self.result_title.config(text="", bg="#efe9d8", fg="#1f2937")
        self.result_detail.config(text="", bg="#efe9d8", fg="#16a34a")
        self.restart_btn.pack_forget()

        self.end_banner.pack_forget()
        self.progress_outer.pack(pady=(4, 14))

        self.feedback_label.config(text="Game Started!", fg="#2563eb")
        self.score_label.config(text="Score: 0")
        self.entry.config(state="normal")
        self.entry.delete(0, tk.END)
        self.entry.focus_set()

        self.start_btn.config(state="disabled")
        self.round_entry.config(state="disabled")
        for btn in self.diff_buttons.values():
            btn.config(state="disabled")

        self.next_round()

    def reset_to_menu(self):
        self.cancel_timer()

        self.game_active = False
        self.current_text = ""
        self.remaining_time = 0

        self.round_label.config(text="Round: 0 / 0")
        self.timer_label.config(text="Time Left: 0.0s", fg="#b91c1c")
        self.wpm_live_label.config(text="Live WPM: 0")
        self.score_label.config(text="Score: 0")
        self.feedback_label.config(text="Press Start Game to begin", fg="#374151")

        self.entry.config(state="disabled")
        self.entry.delete(0, tk.END)

        self.clear_text_display()
        self.update_progress_bar(1.0)

        self.result_title.config(text="", bg="#efe9d8", fg="#1f2937")
        self.result_detail.config(text="", bg="#efe9d8", fg="#16a34a")
        self.restart_btn.pack_forget()

        self.end_banner.pack_forget()
        self.progress_outer.pack(pady=(4, 14))

        self.start_btn.config(state="normal")
        self.round_entry.config(state="normal")
        for btn in self.diff_buttons.values():
            btn.config(state="normal")

    def next_round(self):
        if not self.game_active:
            return

        if self.current_round >= self.total_rounds:
            self.finish_game()
            return

        self.current_round += 1
        self.round_label.config(text=f"Round: {self.current_round} / {self.total_rounds}")

        bank = WORD_BANKS[self.selected_difficulty]
        available = [q for q in bank if q not in self.used_questions]
        if not available:
            self.used_questions = []
            available = bank[:]

        self.current_text = random.choice(available)
        self.used_questions.append(self.current_text)

        self.entry.delete(0, tk.END)
        self.entry.focus_set()

        self.show_text_colored("")
        self.feedback_label.config(text="Type the text below", fg="#374151")

        self.remaining_time = TIME_LIMITS[self.selected_difficulty]
        self.update_timer_label()
        self.update_progress_bar(1.0)
        self.start_countdown()

    def finish_game(self):
        self.cancel_timer()
        self.game_active = False
        self.global_end_time = time.time()

        self.entry.config(state="disabled")
        self.start_btn.config(state="normal")
        self.round_entry.config(state="normal")
        for btn in self.diff_buttons.values():
            btn.config(state="normal")

        elapsed = max(self.global_end_time - self.global_start_time, 0.01)
        minutes = elapsed / 60

        accuracy = 0
        if self.total_chars_typed > 0:
            accuracy = (self.total_correct_chars / self.total_chars_typed) * 100

        wpm = int((self.total_correct_chars / 5) / minutes) if minutes > 0 else 0
        score_percent = (self.score / self.total_rounds) * 100 if self.total_rounds > 0 else 0

        self.clear_text_display()
        self.feedback_label.config(text="Game Finished!", fg="#2563eb")
        self.timer_label.config(text="Time Left: 0.0s", fg="#b91c1c")
        self.wpm_live_label.config(text=f"Live WPM: {wpm}")

        self.progress_outer.pack_forget()

        if score_percent >= 80:
            banner_text = "🎉 恭喜過關！"
            banner_color = "#22c55e"
        elif score_percent >= 50:
            banner_text = "👍 不錯，再加把勁！"
            banner_color = "#f59e0b"
        else:
            banner_text = "💪 下次再努力！"
            banner_color = "#ef4444"

        self.end_banner.config(text=banner_text, bg=banner_color)
        self.end_banner.pack(pady=(4, 14))

        self.result_title.config(text="Game Over", fg="#f8fafc", bg="#243b53")
        self.result_detail.config(
            text=(
                f"Final Score: {self.score}/{self.total_rounds} "
                f"({score_percent:.0f}%)\n"
                f"WPM: {wpm}\n"
                f"Accuracy: {accuracy:.1f}%\n"
                f"Total Time: {elapsed:.1f}s"
            ),
            fg="#22c55e",
            bg="#efe9d8"
        )

        self.target_text.config(state="normal")
        self.target_text.delete("1.0", tk.END)
        self.target_text.insert("1.0", "Game Over")
        self.target_text.tag_add("remaining", "1.0", "1.end")
        self.target_text.config(state="disabled")

        self.restart_btn.pack(pady=10)

    def start_countdown(self):
        self.cancel_timer()
        self.tick()

    def tick(self):
        if not self.game_active:
            return

        self.update_timer_label()

        base_time = TIME_LIMITS[self.selected_difficulty]
        ratio = max(self.remaining_time / base_time, 0)
        self.update_progress_bar(ratio)

        if self.remaining_time <= 0:
            self.total_chars_typed += len(self.entry.get())
            self.feedback_label.config(text="Time's up! Wrong!", fg="#dc2626")
            self.root.after(700, self.next_round)
            return

        self.remaining_time -= 0.1
        self.timer_job = self.root.after(100, self.tick)

    def cancel_timer(self):
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

    def update_timer_label(self):
        time_left = max(self.remaining_time, 0)
        if time_left > 5:
            color = "#16a34a"
        elif time_left > 2:
            color = "#f59e0b"
        else:
            color = "#dc2626"

        self.timer_label.config(
            text=f"Time Left: {time_left:.1f}s",
            fg=color
        )

    def update_progress_bar(self, ratio):
        ratio = max(0, min(1, ratio))
        width = int(600 * ratio)
        self.progress_inner.config(width=width)

        if ratio > 0.6:
            color = "#22c55e"
        elif ratio > 0.3:
            color = "#f59e0b"
        else:
            color = "#ef4444"

        self.progress_inner.config(bg=color)

    def on_typing(self, event=None):
        if not self.game_active:
            return

        typed = self.entry.get()

        self.show_text_colored(typed)
        self.update_live_feedback(typed)
        self.update_live_wpm(typed)

        if typed == self.current_text:
            self.cancel_timer()

            self.score += 1
            self.score_label.config(text=f"Score: {self.score}")

            self.total_chars_typed += len(typed)
            self.total_correct_chars += len(self.current_text)

            self.feedback_label.config(text="Correct!", fg="#16a34a")
            self.entry.delete(0, tk.END)

            self.root.after(500, self.next_round)

    def update_live_feedback(self, typed):
        if typed == "":
            self.feedback_label.config(text="Start typing...", fg="#6b7280")
            return

        if self.current_text.startswith(typed):
            self.feedback_label.config(text="Correct so far", fg="#16a34a")
        else:
            self.feedback_label.config(text="Wrong character detected", fg="#dc2626")

    def update_live_wpm(self, current_typed):
        if not self.game_active or self.global_start_time is None:
            self.wpm_live_label.config(text="Live WPM: 0")
            return

        elapsed = max(time.time() - self.global_start_time, 0.01)
        minutes = elapsed / 60

        temp_correct_chars = self.total_correct_chars

        for i, ch in enumerate(current_typed):
            if i < len(self.current_text) and ch == self.current_text[i]:
                temp_correct_chars += 1

        wpm = int((temp_correct_chars / 5) / minutes) if minutes > 0 else 0
        self.wpm_live_label.config(text=f"Live WPM: {wpm}")

    def show_text_colored(self, typed):
        self.target_text.config(state="normal")
        self.target_text.delete("1.0", tk.END)
        self.target_text.insert("1.0", self.current_text)

        self.target_text.tag_remove("correct", "1.0", tk.END)
        self.target_text.tag_remove("wrong", "1.0", tk.END)
        self.target_text.tag_remove("remaining", "1.0", tk.END)

        current_len = len(self.current_text)
        typed_len = len(typed)

        self.target_text.tag_add("remaining", "1.0", "1.end")

        for i in range(min(current_len, typed_len)):
            start = f"1.{i}"
            end = f"1.{i + 1}"

            if typed[i] == self.current_text[i]:
                self.target_text.tag_remove("remaining", start, end)
                self.target_text.tag_add("correct", start, end)
            else:
                self.target_text.tag_remove("remaining", start, end)
                self.target_text.tag_add("wrong", start, end)

        self.target_text.config(state="disabled")

    def clear_text_display(self):
        self.target_text.config(state="normal")
        self.target_text.delete("1.0", tk.END)
        self.target_text.config(state="disabled")


def main():
    root = tk.Tk()
    app = TypingGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()