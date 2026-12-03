import json
import csv
from pathlib import Path

project = Path(__file__).resolve().parent
source = project / "ipl_json"
output = project / "processed_data"
output.mkdir(exist_ok=True)

match_rows = []
checkpoint_rows = []
skipped = 0


def count_wickets(delivery):
    return sum(
        1 for wicket in delivery.get("wickets", [])
        if wicket.get("kind") != "retired hurt"
    )


def innings_runs(innings):
    return sum(
        delivery["runs"]["total"]
        for over in innings["overs"]
        for delivery in over["deliveries"]
    )


for file in sorted(source.glob("*.json")):
    with open(file, "r", encoding="utf-8") as f:
        game = json.load(f)

    info = game["info"]
    outcome = info.get("outcome", {})
    innings = [
        item for item in game.get("innings", [])
        if not item.get("super_over", False)
    ]

    # Keep completed, standard two-innings matches.
    if len(innings) != 2 or not outcome.get("winner"):
        skipped += 1
        continue

    if outcome.get("method") or outcome.get("result"):
        skipped += 1
        continue

    first, chase = innings
    first_total = innings_runs(first)
    target = chase.get("target", {}).get("runs", first_total + 1)

    # Exclude adjusted targets and tied regulation innings.
    if target != first_total + 1:
        skipped += 1
        continue

    chase_total = innings_runs(chase)

    if chase_total == target - 1:
        skipped += 1
        continue

    chasing_team = chase["team"]
    winner = outcome["winner"]
    success = int(winner == chasing_team)

    # Exclude inconsistent or unusual results.
    if (success and chase_total < target) or (
        not success and chase_total >= target
    ):
        skipped += 1
        continue

    match_id = file.stem
    date = info["dates"][0]
    season = int(date[:4])
    balls_per_over = info.get("balls_per_over", 6)
    max_balls = info.get("overs", 20) * balls_per_over

    runs = 0
    wickets = 0
    legal_balls = 0

    match_rows.append({
        "match_id": match_id,
        "date": date,
        "season": season,
        "batting_first": first["team"],
        "chasing_team": chasing_team,
        "target": target,
        "chase_runs": chase_total,
        "winner": winner,
        "chase_success": success
    })

    for over in chase["overs"]:
        over_runs = 0
        over_wickets = 0
        over_legal = 0

        for delivery in over["deliveries"]:
            scored = delivery["runs"]["total"]
            lost = count_wickets(delivery)
            extras = delivery.get("extras", {})

            runs += scored
            wickets += lost
            over_runs += scored
            over_wickets += lost

            # Wides and no-balls do not use a legal delivery.
            if "wides" not in extras and "noballs" not in extras:
                legal_balls += 1
                over_legal += 1

        # Store checkpoints at the end of complete overs.
        if over_legal != balls_per_over:
            continue

        remaining = max(0, max_balls - legal_balls)
        needed = max(0, target - runs)
        required_rate = (
            needed * balls_per_over / remaining
            if remaining > 0 else 0
        )

        checkpoint_rows.append({
            "match_id": match_id,
            "season": season,
            "chasing_team": chasing_team,
            "overs_completed": over["over"] + 1,
            "runs": runs,
            "wickets_lost": wickets,
            "over_runs": over_runs,
            "over_wickets": over_wickets,
            "target": target,
            "runs_needed": needed,
            "balls_remaining": remaining,
            "required_run_rate": round(required_rate, 2),
            "chase_success": success
        })


def save_csv(filename, rows):
    if not rows:
        print(f"No data generated for {filename}")
        return

    destination = output / filename

    with open(destination, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"Created {filename}: {len(rows)} rows")


print("Total JSON files:", len(list(source.glob("*.json"))))
print("Matches processed:", len(match_rows))
print("Matches excluded:", skipped)

save_csv("matches.csv", match_rows)
save_csv("chase_checkpoints.csv", checkpoint_rows)

print("Preprocessing complete.")
