import json
from math import floor


def parse_line(line):
    parts = line.rstrip("\r\n").split(",")
    if len(parts) != 2:
        raise ValueError("expected 2 values")

    name = parts[0].strip()
    hours_text = parts[1].strip()

    if not hours_text.isdigit():
        raise ValueError("hours must be a whole number")

    hours = int(hours_text)
    if hours < 1 or hours > 12:
        raise ValueError("hours must be from 1 to 12")

    row_entry = (name, hours)
    return row_entry


def meals_earned(hours):
    return floor(hours / 4)


def load_totals(filename):
    try:
        with open(filename, "r") as f:
            totals_map = json.load(f)
            return totals_map
    except FileNotFoundError:
        return {}


totals = load_totals("totals.json")

lines = []
found = True

try:
    with open("today.csv", "r") as f:
        f.readline()
        for line in f:
            lines.append(line)
except FileNotFoundError:
    print("File today.csv not found")
    found = False

if found:
    accepted = 0
    rejected = 0
    today_hours = 0
    errors = []

    line_num = 1
    for line in lines:
        line_num += 1
        if line.strip() == "":
            continue

        try:
            volunteer, hours = parse_line(line)
            totals[volunteer] = totals.get(volunteer, 0) + hours
            today_hours += hours
            accepted += 1
        except ValueError as error:
            rejected += 1
            errors.append(f"line {line_num}: {error}")

    with open("errors.txt", "w") as f:
        for err in errors:
            f.write(err + "\n")

    with open("totals.json", "w") as f:
        json.dump(totals, f, indent=2)

    with open("history.txt", "a") as f:
        f.write(f"{accepted} accepted, {rejected} rejected, {today_hours} hours\n")

    print(f"Accepted shifts: {accepted}")
    print(f"Rejected shifts: {rejected}")
    print(f"Hours today: {today_hours}")
    print(f"Free meals earned: {meals_earned(today_hours)}")

    if len(totals) == 0:
        print("Totals: none")
    else:
        print("Totals:")
        top_name = ""
        top_hours = 0
        first = True
        for name, total in totals.items():
            print(f"  {name}: {total}")
            if first or total > top_hours:
                top_name = name
                top_hours = total
                first = False
        print(f"Top volunteer: {top_name} ({top_hours} hours)")