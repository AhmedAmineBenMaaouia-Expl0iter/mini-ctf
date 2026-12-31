"""Generate the backlog documents from docs/scrum/backlog.yml.

python tools/build_backlog.py                  write the Markdown files
python tools/build_backlog.py --check          fail if they are out of date
python tools/build_backlog.py --jira-csv FILE  also write a Jira import file
"""

import argparse
import csv
import sys
from pathlib import Path

import yaml

FOLDER = Path(__file__).resolve().parent.parent / "docs" / "scrum"
FIBONACCI = {1, 2, 3, 5, 8, 13}
PRIORITIES = {"Must": "Highest", "Should": "High", "Could": "Medium", "Won't": "Low"}


def load():
    data = yaml.safe_load((FOLDER / "backlog.yml").read_text(encoding="utf-8"))
    ids = [p["id"] for p in data["pbis"]]
    assert len(ids) == len(set(ids)), "Duplicate PBI id"
    sprints = {s["id"] for s in data["sprints"]}
    for p in data["pbis"]:
        assert p["points"] in FIBONACCI, f"{p['id']}: points must be a Fibonacci number"
        assert p["priorite"] in PRIORITIES, f"{p['id']}: unknown priority"
        assert p["epic"] in data["epics"], f"{p['id']}: unknown epic"
        assert p["criteres"], f"{p['id']}: no acceptance criteria"
        assert p["sprint"] is None or p["sprint"] in sprints, f"{p['id']}: unknown sprint"
        if p["sprint"]:
            assert p["responsable"] in data["equipe"], f"{p['id']}: unknown owner"
            assert p["taches"], f"{p['id']}: no tasks"
    return data


def points(pbis):
    return sum(p["points"] for p in pbis)


def hours(value):
    return f"{value:g}".replace(".", ",") + " h"


def product_backlog(data):
    lines = [
        "# Product Backlog",
        "",
        "> Fichier généré depuis [backlog.yml](backlog.yml) par `python tools/build_backlog.py`.",
        "",
        f"- **Priorisation :** {data['priorisation']}",
        f"- **Estimation :** {data['estimation']}",
        "",
        "| ID | PBI | Priorité | Complexité | Critères d'acceptation |",
        "|---|---|---|---|---|",
    ]
    for p in data["pbis"]:
        criteria = "<br>".join(f"• {c}" for c in p["criteres"])
        lines.append(
            f"| {p['id']} | **{p['titre']}**<br>{p['story']} | {p['priorite']} "
            f"| {p['points']} | {criteria} |"
        )
    planned = [p for p in data["pbis"] if p["sprint"]]
    lines += [
        "",
        (f"**Total planifié : {points(planned)} points.** "
        "Les PBI « Won't » restent hors des trois sprints."),
        "",
    ]
    return "\n".join(lines)


def sprint_plan(data):
    lines = [
        "# Planification des sprints",
        "",
        "> Fichier généré depuis [backlog.yml](backlog.yml) par `python tools/build_backlog.py`.",
        "",
        "| Sprint | Dates | User stories | Points prévus |",
        "|---|---|---|---|",
    ]
    for s in data["sprints"]:
        pbis = [p for p in data["pbis"] if p["sprint"] == s["id"]]
        start, end = f"{s['debut']:%d/%m/%Y}", f"{s['fin']:%d/%m/%Y}"
        dates = start if start == end else f"{start} – {end}"
        ids = ", ".join(p["id"] for p in pbis)
        lines.append(f"| Sprint {s['id']} | {dates} | {ids} | {points(pbis)} |")
    lines += ["", "Validation finale : mardi 05/01/2027.", ""]
    lines += ["## Charge par personne", "", "| Personne | Points | Heures |", "|---|---|---|"]
    for name in data["equipe"]:
        pbis = [p for p in data["pbis"] if p["responsable"] == name]
        total = sum(t["heures"] for p in pbis for t in p["taches"])
        lines.append(f"| {name} | {points(pbis)} | {hours(total)} |")
    for s in data["sprints"]:
        lines += [
            "",
            f"## Sprint {s['id']}",
            "",
            f"**Sprint Goal :** {s['objectif']}",
            "",
            "| ID PBI | Tâche | Sous-tâche | Estimation en heures | Complexité | Responsable |",
            "|---|---|---|---|---|---|",
        ]
        for p in data["pbis"]:
            if p["sprint"] != s["id"]:
                continue
            for i, task in enumerate(p["taches"]):
                first = i == 0
                lines.append(
                    f"| {p['id'] if first else ''} | {p['titre'] if first else ''} | {task['nom']} "
                    f"| {hours(task['heures'])} | {p['points'] if first else ''} "
                    f"| {p['responsable'] if first else ''} |"
                )
    return "\n".join(lines) + "\n"


def write_jira_csv(data, path):
    """Work items for Jira's CSV import. Original Estimate is in seconds."""
    header = ["Issue ID", "Parent ID", "Issue Type", "Summary", "Description",
              "Priority", "Story Points", "Original Estimate", "Owner", "Sprint"]
    rows = []
    number = {}
    for key, name in data["epics"].items():
        number[key] = len(rows) + 1
        rows.append([number[key], "", "Epic", name, "", "", "", "", "", ""])
    for p in data["pbis"]:
        story_id = len(rows) + 1
        text = p["story"] + "\n\nCritères d'acceptation :\n"
        text += "\n".join(f"- {c}" for c in p["criteres"])
        rows.append([story_id, number[p["epic"]], "Story", f"{p['id']} - {p['titre']}", text,
                     PRIORITIES[p["priorite"]], p["points"], "", p["responsable"] or "",
                     p["sprint"] or ""])
        for task in p["taches"]:
            rows.append([len(rows) + 1, story_id, "Subtask", task["nom"], f"Estimation : {hours(task['heures'])}",
                         "", "", int(task["heures"] * 3600), p["responsable"], ""])
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        csv.writer(file).writerows([header, *rows])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--jira-csv", type=Path)
    args = parser.parse_args()
    data = load()
    files = {
        FOLDER / "product-backlog.md": product_backlog(data),
        FOLDER / "sprint-plan.md": sprint_plan(data),
    }
    if args.check:
        old = [p.name for p, text in files.items()
               if not p.exists() or p.read_text(encoding="utf-8") != text]
        if old:
            sys.exit(f"Out of date: {', '.join(old)}. Run python tools/build_backlog.py")
        print("Backlog documents are up to date.")
    else:
        for path, text in files.items():
            path.write_text(text, encoding="utf-8", newline="\n")
            print(f"Wrote {path.name}")
    if args.jira_csv:
        write_jira_csv(data, args.jira_csv)
        print(f"Wrote {args.jira_csv}")


if __name__ == "__main__":
    main()
