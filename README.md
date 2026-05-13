# 🔬 MARS — Multi-Agent Research System

> **Two AI agents. One research question. A publication-ready report.**

A production-grade, agentic Python system where a **Researcher** and a **Writer** collaborate autonomously to answer complex queries — browsing the web in real time, synthesising findings, and exporting a structured Markdown report.

Built with [CrewAI](https://crewai.com), [LangChain](https://langchain.com), and [OpenAI GPT-4o](https://openai.com).

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![CrewAI](https://img.shields.io/badge/CrewAI-0.67-FF6B6B?style=flat)
![LangChain](https://img.shields.io/badge/LangChain-0.3-1C3C3C?style=flat)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-412991?style=flat&logo=openai)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

---

## 📐 Architecture

```
User Query (CLI)
      │
      ▼
┌─────────────────────────────────────────────┐
│              ResearchCrew (crew.py)          │
│                                             │
│  ┌──────────────────┐  research brief       │
│  │  Researcher Agent│ ─────────────────►    │
│  │  (Senior Analyst)│                  │    │
│  │  + WebSearchTool │                  ▼    │
│  └──────────────────┘  ┌──────────────────┐ │
│                         │   Writer Agent   │ │
│   DuckDuckGo / Tavily   │ (Tech Strategist)│ │
│         ▲               └────────┬─────────┘ │
│         │ searches                │           │
│         └── web ◄────────────────┘           │
└─────────────────────────────────────────────┘
                          │
                          ▼
                 output/YYYYMMDD_topic.md
```

### Why This Design?

| Decision | Rationale |
|---|---|
| **Two specialised agents over one** | Separation of concerns: the Researcher is optimised for gathering (tool-use, multi-search), the Writer for synthesis (structured output, citation format). Mixing roles degrades both. |
| **Sequential process** | The Writer *cannot* start without complete research. No parallelism is possible here — sequential is the honest choice. |
| **Tool wrapped, not raw** | Wrapping DuckDuckGo/Tavily gives us graceful error handling, token budgeting (`MAX_SEARCH_CHARS`), and a single swap point to change providers. |
| **Config module with fail-fast** | Missing API keys raise errors at startup, not mid-run. One-line fix for the user. |
| **Immutable `Config` dataclass** | Prevents accidental mutation of keys/settings during a run. |

---

## 🚀 Quickstart

### 1. Clone & install

```bash
git clone https://github.com/YOUR_USERNAME/mars-multi-agent-research.git
cd mars-multi-agent-research

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API keys

```bash
cp .env.example .env
```

Open `.env` and set your keys:

```env
OPENAI_API_KEY=sk-...          # Required — openai.com/api-keys
OPENAI_MODEL_NAME=gpt-4o-mini  # or gpt-4o for best quality

# Optional — higher quality search (free tier available)
# TAVILY_API_KEY=tvly-...      # app.tavily.com
```

> **DuckDuckGo is used by default** — free, no key needed. Tavily gives richer results for complex topics.

### 3. Run

```bash
# Interactive mode
python main.py

# Direct query
python main.py --query "What are the latest breakthroughs in fusion energy?"

# Quiet mode (no banner, useful for scripting)
python main.py -q "Impact of AI on software jobs" --no-banner
```

Reports are saved to `output/YYYYMMDD_HHMMSS_topic.md`.

---

## 📁 Project Structure

```
mars/
│
├── main.py                  # CLI entry point (argparse + Rich UI)
├── crew.py                  # Orchestration layer (wires everything together)
├── requirements.txt
├── .env.example
├── .gitignore
│
├── agents/
│   └── research_agents.py   # Researcher + Writer persona definitions
│
├── tools/
│   └── search_tools.py      # Provider-agnostic WebSearchTool (Tavily / DDG)
│
├── tasks/
│   └── research_tasks.py    # Task definitions with output contracts
│
├── utils/
│   ├── config.py            # Env var loading + validation
│   ├── file_writer.py       # Timestamped Markdown file export
│   └── logger.py            # Rich-powered centralised logging
│
└── output/                  # Generated reports land here (git-ignored)
```

---

## 🧠 Prompt Engineering Notes

The most impactful decisions in this system are the **agent personas** — each agent's `role`, `goal`, and `backstory` are concatenated into its system prompt by CrewAI.

### Researcher Persona
- **Role:** "Senior Research Analyst" — activates expert-level analytical reasoning patterns the LLM absorbed from training data.
- **Goal:** Instructs the agent to decompose the topic into sub-questions and run separate searches — prevents premature stopping after one result.
- **Backstory:** Encodes constraints ("never fabricate data") and working style ("triangulate across sources") that reduce hallucination.

### Writer Persona
- **Role:** "Technical Content Strategist" — primes structured, authority-conveying prose.
- **Goal:** Specifies the **exact Markdown structure** the report must follow — consistent output the file writer can always parse.
- **Backstory:** Encodes quality standards ("every sentence earns its place") and citation discipline ("numbered references for every URL").

### Tool Description Engineering
The `WebSearchTool.description` field is injected into the Researcher's prompt and directly affects *when* and *how* the tool is called:
```
"Use this tool to search the internet for current, factual information.
Pass a concise, specific query string — not a full sentence or question.
Run multiple searches with different query angles…"
```
Imperative, action-oriented phrasing improves tool-call accuracy over passive descriptions.

---

## 📊 Sample Output Structure

```markdown
# [Title matching the query]

## Executive Summary
3–5 sentence overview of the key findings.

## Background
Context for why this topic matters.

## Key Findings
### Finding 1
Evidence-backed detail with inline citation [1].

### Finding 2
...

## Analysis & Implications
So-what for the reader.

## Key Takeaways
- Bulleted, scannable summary points.

## References
[1] https://source-url-one.com
[2] https://source-url-two.com
```

---

## 🔮 Roadmap

- [ ] **Human-in-the-loop** — pause after research, let user approve before writing
- [ ] **Hierarchical crew** — manager LLM coordinates 3+ specialised sub-agents
- [ ] **Gradio web UI** — browser-based query input and live report preview
- [ ] **PDF export** — convert Markdown reports to styled PDFs via `weasyprint`
- [ ] **Memory layer** — persist research across runs to avoid redundant searches
- [ ] **Evaluation harness** — score report quality using an LLM-as-judge approach

---

## 👤 Author

**Ali Hamza**
- GitHub: [@alihamza701](https://github.com/alihamza701)
- LinkedIn: [alihamzarasheed](https://www.linkedin.com/in/alihamzarasheed/)
- Kaggle: [alihamzarasheed](https://www.kaggle.com/alihamzarasheed)

---

## 📄 License

MIT — see [LICENSE](LICENSE) for details.
