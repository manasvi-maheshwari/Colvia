# Used as a backup, in case the AI is down or unsure
MARK_WORDS = ["marks", "score", "gpa", "percent", "grade"]


def is_marks_column(column, suggestions):
    # It's a marks column if the AI says so, OR if its name has one of our words
    if suggestions.get(column) == "Marks":
        return True
    return any(word in column.lower() for word in MARK_WORDS)


def find_problems(columns, rows, suggestions):
    problems = []

    for column in columns:
        if not is_marks_column(column, suggestions):
            continue

        small = []       # numbers from 0 to 10
        big = []         # numbers above 10
        unreadable = []  # things like "absent", "A+" or an empty box

        for row in rows:
            text = (row.get(column) or "").strip()
            try:
                number = float(text.rstrip("%"))  # so that "87%" also works
            except ValueError:
                unreadable.append(text or "(empty)")
                continue

            if 0 <= number <= 10:
                small.append(number)
            elif number > 10:
                big.append(number)
            else:
                unreadable.append(text)  # negative numbers, for example

        # [:5] shows only 5 examples, so a big file doesn't flood the screen
        if small and big:
            problems.append(
                f"'{column}' may mix different scales: "
                f"{len(small)} values are 10 or below (like {small[:5]}), "
                f"{len(big)} are above 10 (like {big[:5]})"
            )
        if unreadable:
            problems.append(
                f"'{column}' has {len(unreadable)} values that aren't valid numbers, like {unreadable[:5]}"
            )

    return problems