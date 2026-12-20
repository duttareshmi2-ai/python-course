"""3-part sound bingo: best score, tick once, and completed lines.

This beginner-friendly version accepts sound guesses typed by the user.
It does not record audio or run an AI model. Real model guesses can
be passed to update_board() as {sound_name: confidence} dictionaries.
"""

SURE = 0.80

# The sound names that count for each square. Change these to suit your game.
SQUARES = [
    ["dog", "bark"], ["cat", "meow"], ["bird", "chirp"],
    ["bell", "ding"], ["clap", "applause"], ["rain", "water"],
    ["car", "engine"], ["music", "song"], ["laugh", "laughter"],
]

LINES = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Rows
    [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Columns
    [0, 4, 8], [2, 4, 6]              # Diagonals
]

checked = [False] * 9
reported_lines = set()


def best_guesses(all_scores):
    """Part of idea 1: pick the best 3 out of up to 521 sound scores."""
    return sorted(all_scores.items(), key=lambda item: item[1], reverse=True)[:3]


def update_board(all_scores):
    """Input: a dictionary of sound names and model confidence scores (0 to 1)."""
    for position, names in enumerate(SQUARES):
        # Part 1: each square gets its best-matching sound-name score.
        score = max((all_scores.get(name.lower(), 0.0) for name in names), default=0.0)

        # Part 2: tick a square only once, after reaching SURE.
        if score >= SURE and not checked[position]:
            checked[position] = True
            print(f"Ticked square {position + 1}: {names[0]} ({score:.2f})")

    # Part 3: find all fully ticked rows, columns and diagonals.
    for number, line in enumerate(LINES):
        if all(checked[position] for position in line) and number not in reported_lines:
            reported_lines.add(number)
            kind = "row" if number < 3 else ("column" if number < 6 else "diagonal")
            print(f"Completed {kind}: {[position + 1 for position in line]}")


def show_board():
    print("\nBOARD (X = ticked, number = not ticked)")
    for row in range(3):
        cells = [" X " if checked[i] else f" {i + 1} " for i in range(row * 3, row * 3 + 3)]
        print(" | ".join(cells))
    print()


def main():
    print("SOUND BINGO | SURE threshold =", SURE)
    print("Each square accepts these sound names:")
    for i, names in enumerate(SQUARES, start=1):
        print(f"{i}: {', '.join(names)}")
    print("\nEnter guesses as sound:score, separated by commas.")
    print("Example: dog:0.90, bell:0.85, bird:0.81")
    print("You can also supply scores from a 521-class audio model.")
    print("Type q to quit.\n")
    show_board()

    while True:
        text = input("Sounds and scores (or q): ").strip()
        if text.lower() == "q":
            break
        if not text:
            continue
        try:
            scores = {}
            for item in text.split(","):
                name, value = item.strip().rsplit(":", 1)
                name = name.strip().lower()
                score = float(value)
                if not name or not 0 <= score <= 1:
                    raise ValueError("Names must be present and scores must be 0 to 1")
                scores[name] = score
        except ValueError:
            print("Invalid input. Try: dog:0.90, bell:0.85")
            continue

        print("Top 3 guesses:", best_guesses(scores))
        update_board(scores)
        show_board()
        if all(checked):
            print("All squares ticked!")
            break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
