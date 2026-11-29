# Pit Wall profile: setup, migration and activation

## How it works
Think of a pit wall radio. A visitor's click is a **radio message** (a pre-filled GitHub issue), the workflow is the **race engineer** who hears it, `data/*.json` is the **logbook**, and the README plus SVGs are the **timing screen** that gets redrawn.

`click → Create issue → arcade.yml → scripts/bot.py → commit → reply → close issue`

## What was wrong before
| Problem | Effect | Fix |
|---|---|---|
| Six move links typed by hand | After the first turn they stop matching the board | Links are rebuilt from every legal move |
| Links used `labels=chess` | GitHub documents a 404 for people not allowed to add labels | No labels; the workflow reads the issue title |
| Bot chose random moves | Weak opponent | 3-move-deep search with capture checks |
| Illegal moves still said "Move played!" | Confusing | Honest accept or reject reply |
| Only the FEN was saved | Repetition history was lost | The full move list is saved |
| Clicks could overlap | Push conflicts or lost moves | One run at a time, retries, and every run handles all open game issues |

## Files
| Path | Job |
|---|---|
| `README.md` | Your profile. Never delete the `PIT` and `CHESS` START/END comment markers |
| `.github/workflows/arcade.yml` | Runs both games. **Replaces `chess.yml`** |
| `.github/workflows/snake.yml` | Restyled snake |
| `scripts/bot.py` | Reads issues, saves, replies |
| `scripts/chess_game.py` | Chess rules glue, bot, 3D-style board |
| `scripts/pit_game.py` | Race game |
| `scripts/svgkit.py` | **All colours** |
| `scripts/build_art.py` | **All resume content in the artwork** |
| `scripts/make_readme.py` | Rebuilds the README from scratch (overwrites manual edits) |
| `data/*.json` | Game state, scores, players |
| `assets/*.svg` | Artwork and live boards |

## Step 1. Back up and replace (about 5 minutes)
Unzip the download. Use Git rather than web drag-and-drop, which can miss the `.github` folder.

```bash
git clone https://github.com/Nitheskumar123/Nitheskumar123.git
cd Nitheskumar123
git branch backup-old
git push origin backup-old          # your old profile is now safe

git rm -r -q README.md assets .github
```
Now copy **the contents** of the unzipped `pitwall` folder into this folder.

- macOS / Linux: `cp -R /path/to/pitwall/. .`
- Windows PowerShell: `Copy-Item "C:\path\to\pitwall\*" . -Recurse -Force`

```bash
git add -A
git status      # expect arcade.yml added and chess.yml removed (Git may show it as renamed)
git commit -m "Pit Wall profile redesign"
git push origin main
```
The new chess game starts from move 1. Your old two-turn game stays in `backup-old`.

## Step 2. Check your settings
Open the repo, then **Settings**. You changed things earlier, so check every row.

| Where | Set to | Why |
|---|---|---|
| General → Features → **Issues** | Ticked | Moves arrive as issues |
| Actions → General → Actions permissions | **Allow all actions and reusable workflows** | The snake uses two third-party actions. A stricter allow-list also works if it includes them and GitHub's own |
| Actions → General → Workflow permissions | **Read repository contents** is enough | Each workflow file requests the write access it needs. If an organisation or policy blocks this, you will see a 403 |
| Same page → "Allow GitHub Actions to create and approve pull requests" | Unticked | Not used |
| Branches and Rules → Rulesets | Nothing that blocks direct pushes to `main` | The bot pushes there |
| Moderation options → Interaction limits | Off | Limits can stop visitors opening issues |
| Secrets and variables → Actions | Nothing needed | If you created a personal token only for this, delete and revoke it |
| Pages | Not needed | |
| Issues → Labels → `chess` | Optional to delete | No longer used |

Keep the `output` branch. The snake lives there.

## Step 3. Activate
1. Open the **Actions** tab. If GitHub asks you to enable workflows, do so. If either one shows as disabled, open it and click **Enable workflow**.
2. **Generate Contribution Snake** → **Run workflow** → branch `main`. Wait for the green tick. This creates `snake.svg`; the snake image stays broken until then.
3. **Arcade (Chess + Pit Wall)** → **Run workflow**. It should pass. With no moves waiting, it may commit nothing.
4. Visit `https://github.com/Nitheskumar123`.

## Step 4. Test
1. Under Pit Wall, click **PUSH**, then **Create** without changing the title.
2. Within a minute or so the issue should get a reply and close. Lap shows 1 / 15.
3. Play one chess move the same way.
4. Open an old move link again. You should get "board moved on".
5. **Most important:** ask a friend, or use a second account, to make one move. Your own account has extra permissions, so testing alone can hide visitor problems.

Images are cached, so refresh after a few minutes if the board looks old.

**Optional:** to stop an email for every move, set the repo's **Watch** button to Ignore or Custom. Ignore also silences real issues on this repo.

## Owner controls
You can reset a game at any time. Open a new issue with the title `chess|new|G-P|go` or `pit|new|R-L|go`:
- `G-P` = `game` from `data/chess.json`, then the number of entries in `moves` (fresh first game: `1-0`)
- `R-L` = `race` and `lap` from `data/pit.json` (fresh first race: `1-0`)

Visitors can start a new game only after the current one ends.

## Customising
| Change | Edit | Then run |
|---|---|---|
| Resume text, skills, projects | `scripts/build_art.py`, plus the plain-text block in `README.md` | `python scripts/build_art.py` |
| Colours | `scripts/svgkit.py` | `build_art.py`, then `bot.py render` |
| Chess strength | `DEPTH` in `chess_game.py` (2 easier, 4 much slower) | nothing |
| Race length or balance | `LAPS`, `TYRES`, `MODES` in `pit_game.py` (change between races) | `bot.py render` |
| Snake colours | `outputs:` in `snake.yml` | Run the snake workflow |
| Email | `mailto:` in `README.md` | nothing |
| Project card links | `href` values in `README.md` (they are repo **searches** for now; paste exact repo URLs) | nothing |

Before running scripts locally: `pip install -r requirements.txt`. Run `git pull` first, because the bot commits to your repo.

If you rebuild with `make_readme.py`, run `python scripts/bot.py render` straight after.

## Adding another game
Create `scripts/mygame.py` with `new_state`, `token`, `play`, `render` and `menu` (copy the shape of `pit_game.py`). Then, in `bot.py`, add it to `GAMES`, `COMMAND`, the title prefix check and the "Moves/Calls" label. Add `<!-- MYGAME:START -->` and `<!-- MYGAME:END -->` to the README. In `arcade.yml`, add its title prefix to `if:` and its SVG to `git add`.

## Troubleshooting
| Symptom | Check |
|---|---|
| No workflow run after creating an issue | `arcade.yml` is on `main`; workflow enabled; title starts with `chess\|` or `pit\|` |
| Run skipped | The title was edited before creating |
| `403` on push, comment or close | Workflow permissions or organisation policy |
| Push rejected, protected branch | Branch rule or ruleset on `main` |
| "README.md must contain exactly one..." | A START/END marker was removed or duplicated |
| An issue stays open | Read the failed run's log, fix it, then **Run workflow** on Arcade |
| A move saved but got no reply | The reply step failed. Re-running will say the board moved on, which is expected |
| Snake image broken | Run the snake workflow; check `snake.svg` exists on `output` |
| Snake stopped updating | GitHub can disable schedules in inactive public repos; re-enable it |

## Credits
Chess rules and piece artwork: [python-chess](https://github.com/niklasf/python-chess) (see its licence). Snake: [Platane/snk](https://github.com/Platane/snk). Contact badges: shields.io. All other artwork is generated by the scripts here.
