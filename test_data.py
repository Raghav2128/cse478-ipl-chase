import json
from pathlib import Path

file_path = Path("ipl_json/335982.json")

with open(file_path, "r", encoding="utf-8") as file:
    match = json.load(file)

print("Date:", match["info"]["dates"][0])
print("Teams:", match["info"]["teams"])
print("Winner:", match["info"]["outcome"]["winner"])

for number, innings in enumerate(match["innings"], start=1):
    total_runs = 0
    total_wickets = 0

    for over in innings["overs"]:
        for delivery in over["deliveries"]:
            total_runs += delivery["runs"]["total"]
            total_wickets += len(delivery.get("wickets", []))

    print(f"Innings {number}: {innings['team']}")
    print(f"Score: {total_runs}/{total_wickets}")
