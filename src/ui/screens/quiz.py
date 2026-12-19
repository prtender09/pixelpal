"""PixelPal - quiz screen: pick difficulty, answer, see score, keep history.

A fully offline multiple-choice quiz: pick a difficulty, answer a few
questions, and see the score right away. Past scores stay saved so
the user can chase their best.
"""
import tkinter as tk
from src.features import quiz
from src.ui import theme, widgets


class QuizScreen:
    """Builds the quiz screen and keeps track of the current round
    (which questions are shown and what's picked for each)."""

    def build(self, parent, app):
        """Lay out the quiz screen inside `parent`.

        parent is the content frame; app is the App object (for the
        signed-in user, whose scores get recorded).
        """
        self.app = app
        self._answers = {}  # question index -> its radio-button choice
        frame = widgets.scrollable(parent)
        c = frame

        widgets.label(c, "Quiz", size=20, weight="bold").pack(anchor="w")
        widgets.label(c, "Answer a few questions, beat your best score, have a go!",
                      size=10, color=theme.MUTED).pack(anchor="w", pady=(0, 10))

        # The difficulty picker: one of easy / medium / hard.
        flt = tk.Frame(c, bg=theme.BG)
        flt.pack(fill="x", pady=(0, 10))
        widgets.label(flt, "Difficulty:", size=9, color=theme.MUTED).pack(side="left")
        self.diff_var = tk.StringVar(value="easy")
        # widgets.dropdown handles OptionMenu's constructor quirks for us.
        widgets.dropdown(flt, self.diff_var, ["easy", "medium", "hard"]).pack(side="left", padx=6)
        widgets.button(flt, "New round", self._new_round, accent=True).pack(side="left", padx=4)

        # Where the score shows up after checking - empty until then.
        self.result_box = widgets.label(c, "", size=12, color=theme.OK, bg=theme.BG)
        self.result_box.pack(anchor="w", pady=(0, 8))

        self.questions_box = tk.Frame(c, bg=theme.BG)
        self.questions_box.pack(fill="x")

        # A short list of past scores under the questions.
        self.hist_box = tk.Frame(c, bg=theme.BG)
        self.hist_box.pack(fill="x", pady=(16, 0))
        widgets.label(c, "Recent scores", size=12, weight="bold").pack(anchor="w", pady=(0, 6))
        self._render_history()
        return frame

    def _new_round(self):
        """Start a fresh round: clear the old questions and draw three new
        ones from the chosen difficulty."""
        for w in self.questions_box.winfo_children():
            w.destroy()
        self._answers = {}
        self.result_box.config(text="")
        qs = quiz.load_questions(difficulty=self.diff_var.get(), limit=3)
        if not qs:
            widgets.label(self.questions_box, f"No {self.diff_var.get()} questions yet - try an easier level or check back soon.",
                          size=10, color=theme.MUTED).pack(anchor="w")
            return
        # Remember the round's questions so _check() can grade them.
        self._round = {"questions": qs}
        for i, q in enumerate(qs):
            card = widgets.card(self.questions_box)
            card.pack(fill="x", pady=4)
            widgets.label(card, f"{i+1}. {q['question']}", size=11, weight="bold").pack(anchor="w")
            row = tk.Frame(card, bg=theme.CARD)
            row.pack(anchor="w", pady=(6, 0))
            # One correct answer plus three dummies, shuffled so the
            # right letter isn't always the same.
            options = [q["correct_answer"], q["wrong1"], q["wrong2"], q["wrong3"]]
            import random
            random.shuffle(options)
            # One radio group per question: a StringVar holds the
            # picked choice for that question.
            var = tk.StringVar()
            for opt in options:
                tk.Radiobutton(row, text=opt, variable=var, value=opt,
                               bg=theme.CARD, fg=theme.TEXT, activebackground=theme.CARD,
                               activeforeground=theme.TEXT, selectcolor=theme.CARD,
                               font=theme.font(10)).pack(anchor="w")
            # Remember this question's choice so we can grade it later.
            self._answers[i] = var
        widgets.button(self.questions_box, "Check answers", self._check, accent=True).pack(anchor="w", pady=10)

    def _check(self):
        """Grade the round, save the score, and show the result."""
        # No round started yet (or it was never built) - nothing to check.
        if not getattr(self, "_round", None):
            return
        qs = self._round["questions"]
        # Read each question's picked answer, in the same order.
        picked = [self._answers[i].get() for i in range(len(qs))]
        res = quiz.play(qs, picked)
        # Keep a record so it shows up under "Recent scores" later.
        quiz.record(self.app.user["id"], "gaming", self.diff_var.get(), res["score"], res["total"])
        self.result_box.config(
            text=f"Score: {res['score']} / {res['total']}" +
                 ("  🏆 All correct!" if res["score"] == res["total"] else ""))
        self._render_history()

    def _render_history(self):
        """Show the last 5 quiz rounds under the questions."""
        for w in self.hist_box.winfo_children():
            w.destroy()
        rows = quiz.scores(self.app.user["id"])[:5]
        if not rows:
            widgets.label(self.hist_box, "No scores yet - play a round!",
                          size=9, color=theme.MUTED).pack(anchor="w")
        for r in rows:
            widgets.label(self.hist_box,
                          f"{r['score']}/{r['total']}  ·  {r['difficulty']}  ·  {r['played_at']}",
                          size=10).pack(anchor="w", pady=2)
