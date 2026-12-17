def find_problems(columns, rows):
    problems = []

    for column in columns:
        if "marks" not in column.lower():
            continue

        small = []  
        big = []   

        for row in rows:
            try:
                number = float(row[column])
            except (TypeError, ValueError):
                continue

            if 0 <= number <= 10:
                small.append(number)  
            elif 10 < number <= 100: 
                big.append(number)

        if small and big:
            problems.append(
                f"'{column}' may mix different scales: "
                f"{small} look like GPA or CGPA, but {big} look like percentages"
            )

    return problems