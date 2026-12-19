"""PixelPal - chatbot brain.

Routes a user message:
  - text starting with '/' -> offline command system (no AI needed)
  - anything else          -> Ollama local model, with conversation context

Everything runs on this PC. No cloud, no paid API.
"""
from src import ollama_handler, config
from src.bot import commands

# Instructions the AI follows every time: who it is and how it should behave.
# Sent ahead of the conversation as a "system" message.
SYSTEM_PROMPT = (
    "You are PixelPal, a friendly personal gaming & entertainment companion. "
    "Keep replies short and warm. Recommend games, movies and activities the "
    "user can actually play locally or offline. If a request is out of scope, "
    "say so plainly and suggest something fun instead."
)


class ChatBot:
    """One chatbot for one user, asking questions of the local AI model."""

    def __init__(self, user_id, model=None):
        """Remember whose chatbot this is, and which model to ask.

        model can be left out - then the project default model is used.
        """
        self.user_id = user_id
        self.model = model or config.DEFAULT_MODEL

    def reply(self, history, user_text):
        """Return the assistant's reply string.

        history = list of {"role": ..., "content": ...} prior messages
        (oldest first). Commands (leading '/') are handled offline and never
        reach the model, so they keep working when Ollama is offline.
        """
        text = (user_text or "").strip()
        if text.startswith("/"):
            return commands.run_command(self.user_id, text)

        if not ollama_handler.is_available():
            return (
                "⚠️ I'm a bit quiet right now, because Ollama isn't running on this PC. "
                "Start Ollama from its tray icon (bottom-right corner of the screen), "
                "or try an offline command like /help in the meantime."
            )

        # Build the full conversation to send:
        # the instructions, then the recent history, then the new message.
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        # Only the last 10 messages, to keep context small for a tiny model
        # (fewer words to process = faster answers).
        messages.extend(history[-10:])  # keep context small for a tiny model
        messages.append({"role": "user", "content": text})

        answer = ollama_handler.chat(self.model, messages, timeout=config.OLLAMA_TIMEOUT)
        if answer is None:
            return "⚠️ I didn't get an answer from the AI just now. Give it a moment and try again."
        # .strip() trims stray leading/trailing blank lines the model adds.
        return answer.strip()
