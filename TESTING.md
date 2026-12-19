# PIXELPAL - Testing Checklist (Phase 10)

Work through this list in order. Tick each item as you pass it.
The automated tests (37 of them) cover the "data logic" parts;
this checklist covers the *human* parts - clicking around the real window.

## 0. Run the automated tests first
Command (in a terminal inside the project folder):
    .\.venv-1\Scripts\python.exe -m pytest tests -q
Expected result:  37 passed
If anything fails, stop here and fix that first - the rest of the
checklist assumes the data layer is healthy.

## 1. First launch
    .\.venv-1\Scripts\python.exe main.py
- [ ] A dark window titled "PixelPal - local AI companion" opens
- [ ] It shows the Login card (PIXELPAL heading, two text boxes, Sign in button)

## 2. Registration
- [ ] Click "New here? Create an account"
- [ ] Register with: username "tester" / email "tester@example.com" / password "test123"
- [ ] You land on the Dashboard greeting "Welcome back, tester"
- [ ] Registering the SAME username again on a new account -> friendly error
      "Username or email already exists."

## 3. Login / logout
- [ ] Click Logout (bottom of sidebar) -> back to the Login card
- [ ] Log in with the WRONG password -> "Incorrect password."
- [ ] Log in with the CORRECT password -> straight back to the Dashboard

## 4. Chat + offline commands (Ollama OFF is fine for this section)
- [ ] Open Chat, type  /help  -> list of offline commands appears
- [ ] Type  /games  -> game suggestions appear (no AI needed)
- [ ] Type  /joke  -> a joke appears
- [ ] Type  /quiz  -> 3 multiple-choice questions appear
- [ ] Type  /entertainment  -> movie/TV/music picks appear
- [ ] These all still work even if Ollama is closed (try it)

## 5. Chat + AI (Ollama ON - start it from the tray icon)
- [ ] Type "recommend a cozy game to play tonight"
- [ ] A "Thinking ..." indicator shows while waiting, then a reply appears
- [ ] Open Chat, start a second chat with the "+ New" button, type
      "what did I just ask you?" -> the AI does NOT know (conversations
      are separate) but your old chat is still in the sidebar
- [ ] Close the app, reopen it, click the chat in the sidebar ->
      the saved messages come back

## 6. Gaming
- [ ] Open the Games screen - the starter catalogue shows (Minecraft,
      Hollow Knight, Celeste, ...)
- [ ] Set Mode = multiplayer, tap Filter - only team games show
- [ ] Star a game -> the star lights up and it appears under "Your favourites"
- [ ] "+ Add a game": add "My Test Game" / genre "Puzzle" -> it shows up
- [ ] Remove it again -> it's gone

## 7. Entertainment
- [ ] Movie picks list shows (The Grand Budapest Hotel, ...)
- [ ] Tell me a joke button shows a joke
- [ ] Filter by category music -> only music picks

## 8. Quiz
- [ ] New round (easy) -> 3 questions with answer choices
- [ ] Check answers -> "Score: X / 3" appears
- [ ] The score shows up under "Recent scores"

## 9. History
- [ ] Two of your chats are listed with their titles
- [ ] "Open" jumps to that chat in the Chat screen
- [ ] "Delete" removes it from the list (its messages go with it)

## 10. Profile + Settings
- [ ] Profile shows your username, email and account id
- [ ] Save a favourite genre -> reopen the app -> it's remembered
- [ ] Settings shows Ollama status (green = online) and the model picker

## 11. Data persistence (the big one)
- [ ] Close the app completely, reopen it, log in
- [ ] Your chats, favourites and quiz scores are all still there
- [ ] The database file is  pixelpal.db  in the project folder - it grows
      as you use the app

## 12. Account deletion
- [ ] Profile -> Danger zone -> Delete my account -> confirm
- [ ] You're returned to the Login card, and the old account no longer logs in
