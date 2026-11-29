"""Runs the arcade.
  python scripts/bot.py render    redraw boards and README menus (no network)
  python scripts/bot.py process   apply every open game issue, oldest first
  python scripts/bot.py reply     comment on and close the processed issues
"""
import json
import os
import re
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

import chess_game
import pit_game

ROOT = Path(__file__).resolve().parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY", "Nitheskumar123/Nitheskumar123")
OWNER = REPO.split("/")[0]
RESULTS = Path(os.environ.get("RUNNER_TEMP", tempfile.gettempdir())) / "arcade_results.json"
COMMAND = re.compile(r"(chess|pit)\|(move|call|new)\|(\d{1,6}-\d{1,4})\|([a-z0-9-]{1,12})")
GAMES = {"chess": chess_game, "pit": pit_game}


def link(game, verb, tok, arg):
    q = urllib.parse.urlencode({"title": f"{game}|{verb}|{tok}|{arg}",
                                "body": "Just press the green Create button. Keep the title unchanged."})
    return f"https://github.com/{REPO}/issues/new?{q}"


def load(name):
    path = ROOT / "data" / f"{name}.json"
    return json.loads(path.read_text()) if path.exists() else GAMES[name].new_state()


def board_table(state, unit):
    top = sorted(state["players"].items(), key=lambda kv: (-kv[1], kv[0].lower()))[:5]
    if not top:
        return "_No players yet. Be the first name on this board._"
    # plain profile links, no @mention, so nobody gets notified on every update
    return "\n".join([f"| # | Player | {unit} |", "|:-:|:--|:-:|",
                      *(f"| {i} | [{u}](https://github.com/{u}) | {n} |" for i, (u, n) in enumerate(top, 1))])


def between(readme, tag, content):
    start, end = f"<!-- {tag}:START -->", f"<!-- {tag}:END -->"
    if readme.count(start) != 1 or readme.count(end) != 1:
        raise SystemExit(f"README.md must contain exactly one {start} and one {end}")
    head, rest = readme.split(start)
    return f"{head}{start}\n{content}\n{end}{rest.split(end)[1]}"


def save(states):
    (ROOT / "data").mkdir(exist_ok=True)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for name, state in states.items():
        game, tag = GAMES[name], name.upper()
        (ROOT / "data" / f"{name}.json").write_text(json.dumps(state, indent=2) + "\n")
        # a new filename for every position, so no cache can serve an old picture
        image = f"{name}-{game.token(state)}.svg"
        for stale in [*(ROOT / "assets").glob(f"{name}-*.svg"), ROOT / "assets" / f"{name}.svg"]:
            stale.unlink(missing_ok=True)
        (ROOT / "assets" / image).write_text(game.render(state), encoding="utf-8")
        block = (f'<p align="center"><img src="assets/{image}" width="100%" alt="Live {name} game"></p>\n\n'
                 f'{game.menu(state, link)}\n\n<details><summary><b>🏆 Top players</b></summary>\n\n'
                 f'{board_table(state, "Moves" if name == "chess" else "Calls")}\n\n</details>')
        readme = between(readme, tag, block)
    (ROOT / "README.md").write_text(readme, encoding="utf-8")


def api(path, payload=None, method=None):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}{path}", method=method,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Authorization": f'Bearer {os.environ["GITHUB_TOKEN"]}', "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def open_issues():
    found = {i["number"]: i for i in api("/issues?state=open&sort=created&direction=asc&per_page=100")
             if "pull_request" not in i}
    event = os.environ.get("GITHUB_EVENT_PATH")
    if event and Path(event).exists():        # the new issue may not be in the list yet
        issue = json.loads(Path(event).read_text()).get("issue")
        if issue and issue.get("state") == "open":
            found.setdefault(issue["number"], issue)
    return [found[n] for n in sorted(found)]


def apply(states, issues):
    results = []
    for issue in issues:
        title = issue["title"].strip()
        if not title.startswith(("chess|", "pit|")):
            continue                           # never touch ordinary issues
        m = COMMAND.fullmatch(title)
        user = issue["user"]["login"]
        if not m:
            ok, msg = False, "I could not read that command. Use a link on the profile and keep the title unchanged."
        else:
            name, verb, tok, arg = m.groups()
            action = "new" if verb == "new" else arg
            ok, msg = GAMES[name].play(states[name], action, tok, user, user.lower() == OWNER.lower())
        results.append({"number": issue["number"], "ok": ok, "message": msg})
    return results


def main(cmd):
    if cmd == "reply":
        for r in json.loads(RESULTS.read_text()) if RESULTS.exists() else []:
            icon = "✅" if r["ok"] else "⚠️"
            api(f'/issues/{r["number"]}/comments',
                {"body": f'{icon} {r["message"]}\n\n[Back to the arcade](https://github.com/{OWNER}) (images can take a few minutes to refresh).'})
            api(f'/issues/{r["number"]}', {"state": "closed", "state_reason": "completed" if r["ok"] else "not_planned"}, "PATCH")
        return
    if cmd not in ("render", "process"):
        raise SystemExit(__doc__)
    states = {name: load(name) for name in GAMES}
    if cmd == "process":
        results = apply(states, open_issues())
        RESULTS.write_text(json.dumps(results))
        print(f"processed {len(results)} command(s)")
    save(states)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
