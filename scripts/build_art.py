"""Builds the static artwork. Edit the content below, then run: python scripts/build_art.py"""
from pathlib import Path
from svgkit import *

OUT = Path(__file__).resolve().parent.parent / "assets"
W = 900


def save(name, svg):
    (OUT / name).write_text(svg, encoding="utf-8")


def hero():
    b = []
    for x in range(0, W, 45):
        b.append(f'<path d="M{x} 0V360" stroke="{LINE}" opacity=".35"/>')
    for y in range(0, 360, 45):
        b.append(f'<path d="M0 {y}H{W}" stroke="{LINE}" opacity=".35"/>')
    # five start lights: come on one by one, then all go out
    for i in range(5):
        x = 352 + i * 49
        b.append(rect(x - 18, 24, 36, 36, "#131826", 18, LINE))
        b.append(f'<circle class="l l{i}" cx="{x}" cy="42" r="11" fill="{RED}"/>')
    b.append(text(450, 135, "NITHES KUMAR S", 58, TEXT, SANS, 800, "middle", 'letter-spacing="3"'))
    b.append(rect(255, 153, 390, 4, CYAN, 2))
    b.append(text(450, 187, "FULL STACK  ×  AGENTIC AI  ×  MACHINE LEARNING", 17, CYAN, weight=700, anchor="middle"))
    b.append(text(450, 214, "B.Tech CSE (Core) · VIT Vellore · Class of 2026 · CGPA 9.38", 14, MUTED, anchor="middle"))
    track = "M80 285C80 245 150 245 220 262S350 305 440 280 560 238 660 252 830 250 830 290 760 337 650 322 520 305 420 325 250 345 170 328 80 322 80 285Z"
    b.append(f'<path d="{track}" fill="none" stroke="#1b2336" stroke-width="26"/>')
    b.append(f'<path d="{track}" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="7 11" opacity=".6"/>')
    for colour, delay in ((CYAN, "0s"), (PINK, "-1.1s")):
        b.append(f'<g>{car(colour, .75)}<animateMotion dur="7s" begin="{delay}" repeatCount="indefinite" rotate="auto" path="{track}"/></g>')
    css = (".l{opacity:0;animation:on 7s infinite}" +
           "".join(f".l{i}{{animation-name:on{i}}}@keyframes on{i}{{0%,{6+i*8}%{{opacity:.08}}{7+i*8}%,52%{{opacity:1}}53%,100%{{opacity:.08}}}}" for i in range(5)))
    save("hero.svg", doc(W, 360, "".join(b), "Nithes Kumar S: Full Stack, Agentic AI and Machine Learning", css))


def banner(name, sector, title, sub, colour):
    b = [rect(0, 0, 10, 64, colour, 0),
         text(30, 27, sector, 12, colour, weight=700, extra='letter-spacing="3"'),
         text(30, 50, title, 22, TEXT, SANS, 800),
         text(868, 39, sub, 12, MUTED, anchor="end")]
    for i in range(3):
        b.append(f'<path d="M{874+i*7} 0h4l-10 64h-4z" fill="{colour}" opacity="{.25+i*.25}"/>')
    save(f"banner-{name}.svg", doc(W, 64, "".join(b), title))


EXPERIENCE = [
    ("MAY 2025 – JUL 2025", "AI and Data Intern", "EY GDS", CYAN, [
        "AI flight-booking assistant with LangChain, LangGraph and RAG",
        "Tracking and logging to validate the execution flow of 5+ agents",
        "40% fewer manual booking steps via UI + backend integration",
        "Early AI draft on global oil & gas topics, reviewed by 5+ internal stakeholders"]),
    ("JUL 2025 – DEC 2025", "Prism Intern · ML + DL", "Samsung Prism", VIOLET, [
        "SROIE data: EasyOCR + OpenCV, table rows mapped into aligned blocks",
        "17 spatial features → 2-layer MLP with BatchNorm, 3 alignment classes",
        "PyTorch Graph Attention Network over nodes and spatial edges",
        "Freeze-then-unfreeze + augmentation beat catastrophic forgetting: >95% accuracy"]),
    ("JUN 2024 – JUL 2024", "Summer Intern · Full Stack", "Codenatives", AMBER, [
        "Deployed restaurant site: booking, chat, payment and admin modules",
        "Razorpay real-time payments and PDF invoice downloads",
        "3-layer admin access control across all modules",
        "Tkinter app for employee, client and manager services"]),
]


def experience():
    b = [f'<path d="M34 30V500" stroke="{LINE}" stroke-width="4"/>']
    for i, (when, role, org, c, lines) in enumerate(EXPERIENCE):
        y = 18 + i * 168
        b += [f'<circle cx="34" cy="{y+24}" r="10" fill="{BG}" stroke="{c}" stroke-width="4"/>',
              rect(66, y, 814, 150, PANEL, 12, LINE), rect(66, y, 5, 150, c, 2),
              text(92, y + 30, org, 20, TEXT, SANS, 800), text(92, y + 51, role, 13, c, weight=700),
              text(858, y + 30, when, 12, MUTED, anchor="end")]
        for j, s in enumerate(lines):
            b += [text(92, y + 79 + j * 20, "▸", 13, c), text(112, y + 79 + j * 20, s, 13, TEXT)]
    save("experience.svg", doc(W, 522, "".join(b), "Experience: EY GDS, Samsung Prism, Codenatives"))


PROJECTS = [
    ("consensus", "Consensus Panel", "JUN 2026 – JUL 2026", PINK, "AI debating system", [
        "Multi-agent panel that debates and", "stress-tests product ideas in real time", "Live D3.js force graph of agent links", "and mind changes", "Dashboard: regional risks, feature", "heatmaps and top fixes"], "React · Node.js · Python · D3.js"),
    ("gitmind", "GitMind", "JUL 2025 – PRESENT", CYAN, "Git intelligence platform", [
        "Detects semantic pull-request conflicts", "Dashboard: expertise heatmaps, intent", "debt and conflicts", "Background repository sync and analysis", "Semantic matching of live PRs using", "TF-IDF and LLMs"], "Django · Celery · TF-IDF · LLMs"),
    ("finfoliox", "FinFolio-X", "DEC 2025 – MAY 2026", GREEN, "Agentic financial AI", [
        "Mixture-of-Experts engine fusing", "technical, sentiment and regime signals", "Django REST APIs for multi-agent flows", "Bayesian uncertainty, causal discovery,", "topological analysis and Kelly-based", "risk optimisation"], "LangGraph · LSTM · FinBERT · HMM · Groq"),
]


def projects():
    for key, name, when, c, kind, lines, stack in PROJECTS:
        b = [rect(1, 1, 358, 278, PANEL, 14, c),
             text(20, 32, when, 11, c, weight=700, extra='letter-spacing="1"'),
             text(20, 66, name, 26, TEXT, SANS, 800), text(20, 88, kind, 13, MUTED)]
        b += [text(20, 124 + i * 19, s, 12.5, TEXT) for i, s in enumerate(lines)]
        b += [f'<path d="M20 242H340" stroke="{LINE}"/>', text(20, 262, stack, 11, c)]
        save(f"project-{key}.svg", doc(360, 280, "".join(b), f"{name}: {kind}"))


SKILLS = [
    ("LANGUAGES", CYAN, ["Python", "Java", "C++", "C", "JavaScript", "TypeScript"]),
    ("FRONTEND", PINK, ["HTML", "CSS", "JavaScript", "React", "Tailwind CSS", "Bootstrap"]),
    ("BACKEND", GREEN, ["Django", "Spring Boot", "Node.js", "Express.js", "NestJS", "REST APIs", "Microservices"]),
    ("DEVOPS + CLOUD", AMBER, ["Docker", "Kubernetes", "CI/CD", "Terraform", "AWS"]),
    ("DATABASES", VIOLET, ["MySQL", "PostgreSQL", "MongoDB"]),
    ("ML / DL", CYAN, ["Scikit-learn", "Pandas", "NumPy", "Matplotlib", "Seaborn", "OpenCV", "TensorFlow", "PyTorch"]),
    ("AI TOOLS", PINK, ["LangChain", "LangGraph", "RAG"]),
    ("ALSO WORKED WITH", GREEN, ["RabbitMQ", "Redis", "Apache Kafka", "GraphQL", "Prometheus", "Grafana", "WebSockets", "Socket.IO",
                                 "Postman", "Clerk Auth", "jQuery", "Git", "GitHub", "Ansible", "Celery"]),
]


def skills():
    b, y = [], 20
    for title, c, items in SKILLS:
        b.append(text(24, y + 19, title, 12, c, weight=700))
        x = 200
        for s in items:
            w = len(s) * 7.9 + 22
            if x + w > 880:
                x, y = 200, y + 36
            b += [rect(x, y, w, 28, PANEL, 6, LINE), rect(x, y + 25, w, 3, c, 1),
                  text(x + w / 2, y + 18, s, 12.5, TEXT, anchor="middle")]
            x += w + 8
        y += 46
    save("skills.svg", doc(W, y + 6, "".join(b), "Skills: " + ", ".join(s for _, _, i in SKILLS for s in i)))


def podium():
    cards = [("JPMC CODE FOR GOOD", "FINALIST", "2025 · ~50,000 participants", AMBER),
             ("BINARY BATTLES", "RUNNER-UP", "coding competition · 30 teams", CYAN),
             ("CODECHEF", "3★", "competitive programming", PINK),
             ("LEETCODE", "500+", "problems solved", GREEN)]
    b = []
    for i, (a, big, small, c) in enumerate(cards):
        x = 16 + i * 219
        b += [rect(x, 16, 211, 128, PANEL, 12, LINE), rect(x, 16, 211, 5, c, 2),
              text(x + 105, 49, a, 12, MUTED, weight=700, anchor="middle"),
              text(x + 105, 93, big, 30, c, SANS, 800, "middle"),
              text(x + 105, 122, small, 11, TEXT, anchor="middle")]
    save("podium.svg", doc(W, 160, "".join(b), "Achievements: JP Morgan Code for Good finalist, Binary Battles runner-up, 3 star CodeChef, 500+ LeetCode"))


def education():
    rows = [("B.Tech, Computer Science & Engineering", "Vellore Institute of Technology, Vellore", "9.38 / 10", "2026", CYAN),
            ("XII (CBSE)", "Senthil Public School, Salem", "91.4%", "2022", VIOLET),
            ("X (CBSE)", "Senthil Public School, Salem", "91.0%", "2020", AMBER)]
    b = []
    for i, (p, s, g, yr, c) in enumerate(rows):
        y = 16 + i * 70
        b += [rect(16, y, 868, 60, PANEL, 10, LINE), rect(16, y, 5, 60, c, 2),
              text(40, y + 26, p, 16, TEXT, SANS, 700), text(40, y + 46, s, 12, MUTED),
              text(750, y + 37, g, 19, c, weight=700, anchor="end"), text(858, y + 36, yr, 13, MUTED, anchor="end")]
    b.append(text(450, 246, "GPA consistently above 9.0  ·  2nd rank in JEE Mains among school peers", 12.5, TEXT, anchor="middle"))
    save("education.svg", doc(W, 264, "".join(b), "Education"))


def footer():
    b = [f'<g class="flag">' + "".join(
        f'<rect x="{x*18}" y="{y*10}" width="18" height="10" fill="{TEXT if (x+y)%2 else BG}" opacity=".8"/>'
        for x in range(50) for y in range(2)) + '</g>',
        text(450, 62, "KEEP BUILDING. KEEP SHIPPING.", 22, CYAN, SANS, 800, "middle", 'letter-spacing="3"'),
        f'<g transform="translate(0 90)"><g>{car(PINK, .8)}<animateTransform attributeName="transform" type="translate" from="-40 0" to="940 0" dur="6s" repeatCount="indefinite"/></g></g>']
    save("footer.svg", doc(W, 112, "".join(b), "Keep building. Keep shipping."))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hero()
    banner("arcade", "SECTOR 01", "THE ARCADE", "play from your GitHub account", PINK)
    banner("experience", "SECTOR 02", "RACE HISTORY", "experience", CYAN)
    banner("projects", "SECTOR 03", "THE GARAGE", "projects", GREEN)
    banner("skills", "SECTOR 04", "TELEMETRY", "skills", AMBER)
    banner("podium", "SECTOR 05", "THE PODIUM", "achievements + education", VIOLET)
    experience(); projects(); skills(); podium(); education(); footer()
    print("artwork built")
