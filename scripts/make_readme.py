from pathlib import Path
root = Path(__file__).resolve().parent.parent
U = "https://github.com/Nitheskumar123"
def img(n, alt, w="100%"): return f'<img src="assets/{n}.svg" width="{w}" alt="{alt}">'
def block(n, alt): return f'<p align="center">{img(n, alt)}</p>\n'
parts = [block("hero", "Nithes Kumar S: Full Stack, Agentic AI and Machine Learning"),
f'''<p align="center">
<a href="https://www.linkedin.com/in/s-nithes-kumar-12611a272/"><img src="https://img.shields.io/badge/LinkedIn-07090f?style=for-the-badge&logo=linkedin&logoColor=22e4ff" alt="LinkedIn"></a>
<a href="mailto:nithes262004@gmail.com"><img src="https://img.shields.io/badge/Email-07090f?style=for-the-badge&logo=gmail&logoColor=ff3d8b" alt="Email"></a>
<a href="https://leetcode.com/Nitheskumar123"><img src="https://img.shields.io/badge/LeetCode_500%2B-07090f?style=for-the-badge&logo=leetcode&logoColor=ffc233" alt="LeetCode"></a>
</p>

<p align="center"><b><a href="#-pit-wall">🏎️ Race strategy</a> &nbsp;·&nbsp; <a href="#-holo-chess">♟️ Play chess</a> &nbsp;·&nbsp; <a href="#-contribution-snake">🐍 Snake</a></b></p>
''',
block("banner-arcade", "The Arcade"),
'''## 🏎️ Pit Wall

**You are my race strategist.** One shared car, 15 laps, one rival. Every visitor can call the next lap. Click a call, then press **Create** on the issue page. The bot replies in about a minute.

<details><summary><b>📻 How to win</b></summary>

- **Push** is fast but drains the battery and chews tyres. Below 25% battery it gives no boost.
- **Save** is slower, recharges the battery and protects tyres. Past 65% wear you lose time quickly.
- **Boxing** costs 20s, or only 10s under a safety car.
- Use **two different tyre compounds** or take a 25s penalty.
- Watch the forecast. The rival reacts to weather one lap late.

</details>

<!-- PIT:START -->
<!-- PIT:END -->

## ♟️ Holo Chess

**Visitors play White together against my bot.** Click any legal move below, then press **Create**. The list rebuilds after every turn.

<!-- CHESS:START -->
<!-- CHESS:END -->

## 🐍 Contribution Snake

<p align="center"><img src="https://raw.githubusercontent.com/Nitheskumar123/Nitheskumar123/output/snake.svg" width="100%" alt="Snake eating my contribution graph"></p>
''',
block("banner-experience", "Experience"), block("experience", "EY GDS, Samsung Prism and Codenatives internships"),
block("banner-projects", "Projects"),
'<p align="center">\n' + "\n".join([
 f'<a href="{U}?tab=repositories&q=consensus">{img("project-consensus","Consensus Panel","32%")}</a>',
 f'<a href="{U}?tab=repositories&q=git">{img("project-gitmind","GitMind","32%")}</a>',
 f'<a href="{U}?tab=repositories&q=fin">{img("project-finfoliox","FinFolio-X","32%")}</a>']) + "\n</p>\n",
block("banner-skills", "Skills"), block("skills", "Skills across languages, web, DevOps, databases, ML and AI"),
block("banner-podium", "Achievements and education"), block("podium", "Achievements"), block("education", "Education"),
'''<details><summary><b>📄 Plain-text version (searchable and copyable)</b></summary>

**Experience**
- **AI and Data Intern, EY GDS** (May–Jul 2025): AI flight-booking assistant (LangChain, LangGraph, RAG, Python); tracking and logging for 5+ agents; 40% fewer manual booking steps; early AI draft on global oil & gas topics reviewed by 5+ internal stakeholders.
- **Prism Intern, Samsung Prism** (Jul–Dec 2025): SROIE processing with EasyOCR and OpenCV; 17 spatial features for a 2-layer MLP; PyTorch Graph Attention Network; >95% accuracy after solving catastrophic forgetting.
- **Summer Intern, Codenatives** (Jun–Jul 2024): restaurant site with booking, chat, payment and admin modules; Razorpay and PDF invoices; 3-layer admin control; Tkinter management app.

**Projects**
- **Consensus Panel** (Jun–Jul 2026): multi-agent AI debating system; React, Node.js, Python, D3.js.
- **GitMind** (Jul 2025–present): semantic PR conflict detection; Django, Celery, TF-IDF, LLMs.
- **FinFolio-X** (Dec 2025–May 2026): agentic trading platform; LangGraph, LSTM, FinBERT, HMM, Groq, Django REST, Mixture-of-Experts, Kelly-based risk optimisation.

**Skills:** Python, Java, C++, C, JavaScript, TypeScript · HTML, CSS, React, Tailwind CSS, Bootstrap · Django, Spring Boot, Node.js, Express.js, NestJS, REST APIs, Microservices · Docker, Kubernetes, CI/CD, Terraform, AWS · MySQL, PostgreSQL, MongoDB · Scikit-learn, Pandas, NumPy, Matplotlib, Seaborn, OpenCV, TensorFlow, PyTorch · LangChain, LangGraph, RAG · RabbitMQ, Redis, Apache Kafka, GraphQL, Prometheus, Grafana, WebSockets, Socket.IO, Postman, Clerk Authentication, jQuery, Git, GitHub, Ansible, Celery

**Education:** B.Tech CSE, VIT Vellore, 9.38/10 (2026) · XII CBSE 91.4% (2022) and X CBSE 91.0% (2020), Senthil Public School, Salem

**Achievements:** JP Morgan Code for Good 2025 finalist (~50,000 participants) · Binary Battles runner-up (30 teams) · 3★ CodeChef · 500+ LeetCode problems · GPA consistently above 9.0 · 2nd rank in JEE Mains among school peers

</details>
''',
block("footer", "Keep building. Keep shipping.")]
(root / "README.md").write_text("\n".join(parts), encoding="utf-8")
print("README written. Now run: python scripts/bot.py render")
