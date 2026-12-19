"""PixelPal - AI chat screen: conversations, saved history, offline commands,
and Ollama replies (AI calls run in a background thread so the UI never freezes).

This is the heart of the app: a chat window where the user can talk to
the local AI, use offline '/' commands, switch between saved chats, and
watch each reply appear.
"""
import queue
import logging
import threading
import tkinter as tk
from src import database, config
from src.bot import chatbot
from src.ui import theme, widgets

logger = logging.getLogger(__name__)


class ChatScreen:
    """The chat UI: message log, input row, and the buttons to switch
    between saved conversations. All conversation state (which chat is
    open, the message history) lives on this object."""

    def build(self, parent, app):
        """Lay out the chat screen inside `parent` and start a fresh chat.

        parent is the content frame; app is the App object (for the
        signed-in user and for jumping between screens).
        """
        self.app = app
        self.conv_id = None       # which saved conversation is open right now
        self._messages = []       # the open conversation's messages, for the AI's context
        self._busy = False        # True while waiting on the AI, so double-sends can't happen
        self._reply_queue = queue.Queue()  # thread-safe queue: background thread puts replies here

        frame = tk.Frame(parent, bg=theme.BG)
        frame.pack(fill="both", expand=True)

        # Grid layout:
        #   row 0 = top bar (conversation switcher)        - fixed height
        #   row 1 = message log                            - expands to fill space
        #   row 2 = input row                              - fixed height
        frame.grid_rowconfigure(0, weight=0)
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_rowconfigure(2, weight=0)
        frame.grid_columnconfigure(0, weight=1)

        # ---- top bar: new chat + conversation switcher ----
        top = tk.Frame(frame, bg=theme.PANEL, pady=8)
        top.grid(row=0, column=0, sticky="ew")
        widgets.label(top, "Your chats", size=10, color=theme.MUTED).pack(side="left", padx=(12, 4))
        self.new_btn = widgets.button(top, "+ New chat", self._new_chat)
        self.new_btn.pack(side="left", padx=4)
        # One small button per saved conversation, rebuilt every time
        # the list changes.
        self.conv_btns = []
        self._refresh_convs()

        # ---- message log ----
        # The log is a canvas with a frame of chat bubbles drawn onto it,
        # so it can scroll no matter how long the conversation gets.
        container = tk.Frame(frame, bg=theme.BG)
        container.grid(row=1, column=0, sticky="nsew")
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)

        log = tk.Canvas(container, bg=theme.BG, highlightthickness=0, bd=0)
        vsb = tk.Scrollbar(container, orient="vertical", command=log.yview)
        log.configure(yscrollcommand=vsb.set)
        log.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        self.msg_frame = tk.Frame(log, bg=theme.BG)
        self._win = log.create_window((0, 0), window=self.msg_frame, anchor="nw")

        # Ensure the canvas scrolls with the mouse wheel
        def _on_mousewheel(event):
            log.yview_scroll(int(-1*(event.delta/120)), "units")
        log.bind_all("<MouseWheel>", _on_mousewheel)

        # Keep the bubble frame as wide as the visible area, and re-measure
        # the scrollable region whenever anything is added.
        def _configure_window(e):
            log.itemconfigure(self._win, width=e.width)
            log.configure(scrollregion=log.bbox("all"))

        self.msg_frame.bind("<Configure>", _configure_window)
        self.log = log

        # ---- input row (bottom of chat area) ----
        inp = tk.Frame(frame, bg=theme.BG, pady=10)
        inp.grid(row=2, column=0, sticky="ew")
        inp.grid_columnconfigure(0, weight=1)  # entry expands horizontally

        self.entry = widgets.entry(inp)
        self.entry.grid(row=0, column=0, sticky="ew", padx=(12, 6))
        # Enter sends the message, just like the button.
        self.entry.bind("<Return>", lambda e: self.send())
        # The animated "Thinking ..." indicator, shown while the AI replies.
        self.spinner = widgets.Spinner(inp)
        self.spinner.grid(row=0, column=1, padx=4)
        widgets.button(inp, "Send", self.send, accent=True).grid(row=0, column=2, padx=(0, 12))

        # Open a brand-new empty conversation and wait for input.
        self._new_chat()
        self.entry.focus()
        return frame

    # ---- conversation management ----
    def _refresh_convs(self):
        """Rebuild the row of saved-chat buttons from the database.

        Called whenever a chat is created, renamed or a reply lands, so
        the top bar always mirrors what's saved.
        """
        for b in self.conv_btns:
            b.destroy()
        self.conv_btns = []
        for c in database.list_conversations(self.app.user["id"]):
            # Shorten long titles so the button row doesn't overflow:
            # first 14 characters, with a "…" if there was more.
            title = c["title"][:14] + ("…" if len(c["title"]) > 14 else "")
            # cid=c["id"] captures this conversation's id for the button.
            b = widgets.button(self.new_btn.master, title,
                               lambda cid=c["id"]: self._open_conv(cid))
            b.pack(side="left", padx=3)
            self.conv_btns.append(b)

    def _new_chat(self):
        """Start a fresh, empty conversation and clear the message log."""
        self.conv_id = database.create_conversation(self.app.user["id"])
        self._messages = []
        # Remove every bubble currently drawn in the log.
        for w in self.msg_frame.winfo_children():
            w.destroy()
        self._note("Hi there! Say hello, or tap into an offline command - try /help, /games or /joke.")
        self._refresh_convs()

    def _open_conv(self, cid):
        """Load a saved conversation: pull its messages from the database
        and redraw them as bubbles."""
        self.conv_id = cid
        self._messages = []
        for w in self.msg_frame.winfo_children():
            w.destroy()
        for m in database.get_messages(cid):
            # Keep a copy in memory for the AI's context, and draw it on screen.
            self._messages.append({"role": m["role"], "content": m["content"]})
            self._bubble(m["role"], m["content"])
        self._refresh_convs()

    # ---- messaging ----
    def _model(self):
        """Model chosen in Settings, else the project default."""
        # "model" is the preference key the Settings screen saves under;
        # `or` falls back to the default when nothing was saved yet.
        return database.get_preference(self.app.user["id"], "model") or config.DEFAULT_MODEL

    def send(self):
        """Send the typed message: show it, save it, then ask the AI.

        The AI part happens in a background thread - a small local model
        can take several seconds, and the UI must stay snappy meanwhile.
        """
        text = self.entry.get().strip()
        # Ignore empty messages and double-sends while a reply is in flight.
        if not text or self._busy:
            return
        self.entry.delete(0, "end")
        self._busy = True
        # Lock the box (and Enter key) until the reply comes back.
        self.entry.config(state="disabled")
        self.spinner.start()

        # Draw + save the user's message first, so it shows even if the
        # AI never answers.
        self._bubble("user", text)
        database.add_message(self.conv_id, "user", text)
        # This is the first message of the chat? Give the chat a
        # sensible title from it (e.g. "what should I play...").
        if len(self._messages) == 0:
            database.rename_conversation(self.conv_id, text[:30])
        self._messages.append({"role": "user", "content": text})

        bot = chatbot.ChatBot(self.app.user["id"], model=self._model())
        # AI calls can take seconds (tiny CPU model) -> off the main thread.
        threading.Thread(target=self._fetch, args=(bot, text), daemon=True).start()
        # Start polling the reply queue on the main thread (safe for Tk).
        self.app.root.after(100, self._poll_replies)

    def _fetch(self, bot, text):
        """Runs in the background thread: ask the AI, then put the reply
        in the thread-safe queue for the main thread to pick up.

        `self._messages[:-1]` is the context without the message we just
        sent - that gets appended by the chatbot itself.
        """
        try:
            reply = bot.reply(self._messages[:-1], text)
        except Exception:
            logger.exception("Failed to fetch a chat reply")
            reply = "⚠️ I couldn't generate a reply. Please try again."
        # Put reply in queue; main thread will process it via _poll_replies.
        self._reply_queue.put(reply)

    def _poll_replies(self):
        """Poll the reply queue from the main thread and process any replies.

        This runs on the main thread (via root.after) so it can safely
        touch Tk widgets. Call this repeatedly while a reply is expected.
        """
        if not self.msg_frame.winfo_exists():
            return
        try:
            while True:
                reply = self._reply_queue.get_nowait()
                self._got_reply(reply)
        except queue.Empty:
            pass
        # If we're still busy, schedule another poll.
        if self._busy:
            self.app.root.after(100, self._poll_replies)

    def _got_reply(self, reply):
        """Show the AI's answer and save it (runs on the main thread)."""
        # Unlock the input and stop the spinner now that we're done.
        self._busy = False
        self.entry.config(state="normal")
        self.spinner.stop()
        self._bubble("assistant", reply)
        database.add_message(self.conv_id, "assistant", reply)
        self._messages.append({"role": "assistant", "content": reply})
        # A reply means the chat was updated - refresh the top bar titles.
        self._refresh_convs()
        self.entry.focus()

    # ---- rendering ----
    def _bubble(self, role, text):
        """Draw one message as a chat bubble in the log.

        role is "user" (cyan, hugging the right edge) or
        "assistant" (purple-tinted card, left edge).
        """
        is_user = role == "user"
        # Users' bubbles get the cyan accent; the bot's get a purple-tinted card
        card_bg = theme.ACCENT_2 if is_user else "#231a3a"  # purple-tinted card for AI
        text_color = theme.TEXT
        name_color = theme.TEXT_DIM

        # Container to hold the bubble and align it correctly
        outer = tk.Frame(self.msg_frame, bg=theme.BG)
        outer.pack(fill="x", padx=16, pady=6)

        bubble = tk.Frame(outer, bg=card_bg, padx=14, pady=10,
                          highlightthickness=1, highlightbackground=theme.CARD_HOVER)

        # Use pack inside the outer frame to align the bubble
        bubble.pack(anchor="e" if is_user else "w")

        # Name + time
        name_frame = tk.Frame(bubble, bg=card_bg)
        name_frame.pack(fill="x", pady=(0, 4))
        widgets.label(name_frame, "You" if is_user else "✨ PixelPal",
                      size=8, color=name_color, bg=card_bg).pack(side="left")

        # Create a text widget instead of a label for better wrapping and selection
        # Or just use a label but make sure wraplength is large enough or dynamic
        body = tk.Label(bubble, text=text, font=theme.font(11),
                       fg=text_color, bg=card_bg, justify="left",
                       wraplength=500) # We'll update this on resize
        body.pack(anchor="w", pady=(2, 0))

        def _on_bubble_resize(event):
            # Update wraplength based on current window width
            new_wrap = max(200, self.app.root.winfo_width() - 400)
            body.config(wraplength=new_wrap)

        bubble.bind("<Configure>", _on_bubble_resize)

        # Scroll straight to the newest message.
        self.log.update_idletasks()
        self.log.yview_moveto(1.0)

    def _note(self, text):
        """Show a short system note as if PixelPal said it."""
        self._bubble("assistant", text)
