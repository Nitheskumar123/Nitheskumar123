"""PIT WALL: visitors make one strategy call per lap for a shared car racing a rival."""
import random
from svgkit import *

LAPS = 15
PIT_LOSS, PIT_LOSS_SC = 20.0, 10.0
TYRES = {  # name: (pace offset in seconds, wear per lap, colour)
    "soft": (-0.9, 13, RED), "medium": (0.0, 9, AMBER), "hard": (0.6, 6, TEXT), "wet": (0.2, 8, CYAN)}
MODES = {  # name: (pace, wear multiplier, battery change)
    "push": (-0.7, 1.45, -25), "balanced": (0.0, 1.0, 5), "save": (0.55, 0.65, 22)}
CALLS = [*MODES, *(f"box-{t}" for t in TYRES)]


def conditions(race):
    """Seeded by race number, so every race differs but can be replayed exactly."""
    rng = random.Random(f"race-{race}")
    rain = set()
    if rng.random() < 0.55:
        start = rng.randint(5, 10)
        rain = set(range(start, min(LAPS + 1, start + rng.randint(3, 6))))
    safety = {rng.randint(4, 12)} if rng.random() < 0.6 else set()
    return rain, safety


def fresh_car():
    return {"tyre": "medium", "wear": 0, "battery": 60, "time": 0.0, "used": ["medium"]}


def new_state(race=1, players=None, record=None):
    return {"race": race, "lap": 0, "you": fresh_car(), "rival": fresh_car(),
            "radio": "Lights out soon. Make the first call.", "history": [],
            "players": players or {}, "record": record or {"community": 0, "rival": 0}}


def token(state):
    return f'{state["race"]}-{state["lap"]}'


def drive(car, call, raining, safety):
    """Advance one car by one lap and return that lap's time."""
    pit = 0.0
    mode = call
    if call.startswith("box-"):
        tyre = call[4:]
        car.update(tyre=tyre, wear=0)
        if tyre not in car["used"]:
            car["used"].append(tyre)
        pit, mode = (PIT_LOSS_SC if safety else PIT_LOSS), "balanced"
    pace, wear_x, charge = MODES[mode]
    if mode == "push" and car["battery"] < 25:      # flat battery: no boost, still wears tyres
        pace = 0.0
    car["battery"] = max(0, min(100, car["battery"] + charge))
    offset, wear_rate, _ = TYRES[car["tyre"]]
    t = 90 + offset + pace + car["wear"] * 0.025 + max(0, car["wear"] - 65) * 0.14
    wet_tyre = car["tyre"] == "wet"
    if raining and not wet_tyre:
        t += 7
    if wet_tyre and not raining:
        t += 4
        wear_rate *= 2
    if safety:                                       # everyone slows to the same speed
        t, wear_x = 110, 0.4
    car["wear"] = min(100, round(car["wear"] + wear_rate * wear_x))
    car["time"] += t + pit
    return t + pit


def rival_call(car, lap, rain):
    raining, was_raining = lap in rain, (lap - 1) in rain
    # the rival reacts to a weather change one lap late: that is your opening
    if was_raining and raining and car["tyre"] != "wet":
        return "box-wet"
    if not was_raining and not raining and car["tyre"] == "wet":
        return "box-soft" if LAPS - lap < 5 else "box-medium"
    left = LAPS - lap + 1
    if car["tyre"] != "wet" and left > 1 and (car["wear"] >= 68 or (len(car["used"]) == 1 and lap >= 10)):
        return "box-soft" if left <= 6 else "box-hard"
    if car["battery"] >= 55 and car["wear"] < 55:
        return "push"
    return "save" if car["battery"] < 20 or car["wear"] > 55 else "balanced"


def penalty(car):
    return 0 if len(car["used"]) > 1 else 25         # must run two different compounds


def gap(state):
    """Positive means the community car is ahead."""
    return state["rival"]["time"] - state["you"]["time"]


def play(state, action, token_in, user, is_owner):
    if token_in != token(state):
        return False, "That lap is already done. Refresh the profile and make the next call."
    if action == "new":
        if not (state["lap"] >= LAPS or is_owner):
            return False, "A new race can start only after the chequered flag."
        state.update(new_state(state["race"] + 1, state["players"], state["record"]))
        return True, "New race on the grid."
    if state["lap"] >= LAPS:
        return False, "This race has finished. Use the new race link."
    if action not in CALLS:
        return False, "Unknown strategy call."
    rain, safety = conditions(state["race"])
    lap = state["lap"] + 1
    their = rival_call(state["rival"], lap, rain)
    mine_t = drive(state["you"], action, lap in rain, lap in safety)
    their_t = drive(state["rival"], their, lap in rain, lap in safety)
    if lap in safety:                                # safety car bunches the field
        lead = min(state["you"]["time"], state["rival"]["time"])
        for c in (state["you"], state["rival"]):
            c["time"] = lead + (c["time"] - lead) * 0.4
    state["lap"] = lap
    state["history"] = (state["history"] + [{"lap": lap, "user": user, "call": action}])[-5:]
    state["players"][user] = state["players"].get(user, 0) + 1
    note = f"Lap {lap}: {action.upper()} {mine_t:.1f}s vs rival {their.upper()} {their_t:.1f}s"
    if lap in safety:
        note += " · SAFETY CAR"
    if lap == LAPS:
        for c in (state["you"], state["rival"]):
            c["time"] += penalty(c)
        won = gap(state) > 0
        state["record"]["community" if won else "rival"] += 1
        note = f"CHEQUERED FLAG! {'Community wins' if won else 'Rival wins'} by {abs(gap(state)):.1f}s"
    state["radio"] = note
    return True, note + "."


def forecast(state):
    rain, _ = conditions(state["race"])
    return [(n, n in rain) for n in range(state["lap"] + 1, min(LAPS, state["lap"] + 4) + 1)]


TRACK = ("M110 250C110 190 190 175 270 200S390 255 470 215 560 120 680 130 810 165 790 225 "
         "690 255 700 305 640 345 520 325 400 290 300 335 110 340 110 250Z")


def render(state):
    done = state["lap"] >= LAPS
    rain, safety = conditions(state["race"])
    g = round(gap(state), 1)
    b = [text(28, 40, "PIT WALL", 24, TEXT, SANS, 800), text(28, 62, f'RACE #{state["race"]} · you are the strategist', 12, PINK),
         text(872, 40, f'LAP {state["lap"]} / {LAPS}', 22, TEXT, weight=700, anchor="end"),
         text(872, 62, ("YOU LEAD" if g > 0 else "RIVAL LEADS" if g < 0 else "LEVEL") + f"  {abs(g):.1f}s", 14,
              GREEN if g >= 0 else PINK, weight=700, anchor="end")]
    for i in range(LAPS):
        colour = CYAN if i < state["lap"] else LINE
        b.append(rect(28 + i * 56.4, 78, 50, 6, colour, 3))
    b += [f'<path d="{TRACK}" fill="none" stroke="#1b2336" stroke-width="30" stroke-linejoin="round"/>',
          f'<path d="{TRACK}" fill="none" stroke="{MUTED}" stroke-dasharray="6 10" opacity=".7"/>']
    # the leader runs ahead on the lap animation; the spacing grows with the gap
    offset = min(2.4, 0.35 + abs(g) * 0.08)
    for colour, lead, label in ((CYAN, g >= 0, "YOU"), (PINK, g < 0, "RIVAL")):
        start = -offset if lead else 0
        b.append(f'<g>{car(colour, .85)}<animateMotion dur="8s" begin="{start - 3:.2f}s" repeatCount="indefinite" rotate="auto" path="{TRACK}"/></g>')
    raining_next = bool(forecast(state)) and forecast(state)[0][1]
    if raining_next:
        for i in range(60):
            x, y = (i * 137) % 860 + 20, (i * 53) % 220 + 110
            b.append(f'<path class="drop" d="M{x} {y}l-5 13" stroke="{CYAN}" opacity=".45"/>')
    b.append(text(290, 394, "FORECAST ▸", 12, MUTED, anchor="end"))
    ahead = forecast(state)
    for i, (n, wet) in enumerate(ahead):
        x = 300 + i * 88
        b += [rect(x, 376, 80, 28, PANEL, 6, CYAN if wet else AMBER),
              text(x + 40, 394, f'L{n} {"RAIN" if wet else "DRY"}', 11, CYAN if wet else AMBER, anchor="middle")]
    for x, key, label, colour in ((28, "you", "COMMUNITY CAR", CYAN), (458, "rival", "RIVAL", PINK)):
        c = state[key]
        tyre_colour = TYRES[c["tyre"]][2]
        b += [rect(x, 420, 414, 132, PANEL, 12, colour), text(x + 18, 446, label, 14, colour, weight=700),
              f'<circle cx="{x+378}" cy="446" r="15" fill="{BG}" stroke="{tyre_colour}" stroke-width="6"/>',
              text(x + 352, 451, c["tyre"].upper(), 13, tyre_colour, anchor="end")]
        for i, (name, value, bar) in enumerate((("TYRE WEAR", c["wear"], RED if c["wear"] > 65 else AMBER), ("BATTERY", c["battery"], GREEN))):
            y = 474 + i * 30
            b += [text(x + 18, y + 10, name, 11, MUTED), rect(x + 110, y, 235, 12, LINE, 6),
                  rect(x + 110, y, max(2, 2.35 * value), 12, bar, 6), text(x + 396, y + 11, f"{value}%", 12, TEXT, anchor="end")]
        two = "two compounds used ✓" if len(c["used"]) > 1 else "still needs a 2nd compound (else +25s)"
        b.append(text(x + 18, 539, two, 11, GREEN if len(c["used"]) > 1 else AMBER))
    flag = " · SAFETY CAR WAS OUT" if state["lap"] in safety else ""
    b += [rect(28, 566, 844, 40, "#131a2b", 8, LINE), text(46, 591, "RADIO ▸ " + state["radio"] + ("" if done else flag), 13, TEXT)]
    rec = state["record"]
    b.append(text(450, 632, f'SEASON   community {rec["community"]}  ·  rival {rec["rival"]}', 13, MUTED, anchor="middle"))
    css = ".drop{animation:d .7s linear infinite}@keyframes d{to{transform:translate(-8px,22px)}}"
    return doc(900, 650, "".join(b), f"Pit Wall race {state['race']}, lap {state['lap']} of {LAPS}. {state['radio']}", css)


def menu(state, link):
    if state["lap"] >= LAPS:
        return f'### 🏁 [Start the next race]({link("pit", "new", token(state), "go")})'
    def a(call, label):
        return f'[**{label}**]({link("pit", "call", token(state), call)})'
    return "\n".join([
        "| Stay out | | |", "|:--:|:--:|:--:|",
        f'| {a("push", "🔥 PUSH")} | {a("balanced", "⚖️ BALANCED")} | {a("save", "🔋 SAVE")} |', "",
        "| Box for new tyres | | | |", "|:--:|:--:|:--:|:--:|",
        f'| {a("box-soft", "🔴 SOFT")} | {a("box-medium", "🟡 MEDIUM")} | {a("box-hard", "⚪ HARD")} | {a("box-wet", "🔵 WET")} |'])
