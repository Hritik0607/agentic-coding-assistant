<div align="center">

# 🤖 Agentic Coding Assistant

**A terminal AI assistant that understands your codebase, answers questions with file and line references, and plans and builds multi-step coding tasks under human approval.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1.x-2E8B7A?logo=langchain&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-agents-2E8B7A?logo=langgraph&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--5.5-412991?logo=openai&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector%20store-FF6F61)
![Redis](https://img.shields.io/badge/Redis-semantic%20cache-DC382D?logo=redis&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-tools-6E56CF?logo=modelcontextprotocol&logoColor=white)
![LangSmith](https://img.shields.io/badge/LangSmith-tracing-2E8B7A)

[Architecture](#architecture) · [Features](#features) · [Demo](#demo) · [Tech stack](#tech-stack) · [Getting started](#getting-started) · [Usage](#usage) · [Configuration](#configuration) · [Extending](#extending) · [How it works](#how-it-works) · [Project structure](#project-structure) · [Roadmap](#roadmap)

</div>

---

<a id="architecture"></a>

## 🏗️ Architecture

![System architecture](static/architecture.png)

Three paths run through the system:

1. **Indexing:** project files → tree-sitter parser → chunks → OpenAI embeddings → ChromaDB. This runs on startup, on `/reindex`, after `/plan`, and on every file save.
2. **`/ask`:** semantic cache → (on a miss) the agent with `search_codebase`, skills and MCP tools → answer saved to the cache and to session memory.
3. **`/plan`:** planner → human approval → orchestrator → one task agent per task → LLM judge → retry or complete, with all state in SQLite.

---

<a id="features"></a>

## ✨ Features

| | |
|---|---|
| 🔍 **Agentic RAG over your code** | The agent decides what to search, reads the results, and searches again until it can answer. It can run several searches in parallel. |
| 🌳 **Code-aware indexing** | [tree-sitter](https://tree-sitter.github.io/) splits code into whole functions and classes for 14 languages, so the model sees complete units of code, not arbitrary text windows. |
| ⚡ **Live re-indexing** | A file watcher re-indexes a file within about 1.5 s of saving it. There's no manual rebuild after every change. |
| 🧠 **Semantic cache** | Questions are matched by meaning in Redis. A repeated question is answered in **~0.4 s instead of ~13 s**, with no LLM call. Cached answers are cleared when code changes. |
| 🗺️ **Plan and execute** | `/plan <goal>` turns a goal into a dependency-ordered task list. You approve, edit or reject it, then task agents build it. |
| ✅ **LLM-as-judge with retries** | A cheaper judge model scores each task against its acceptance criteria. Failed tasks retry up to 3 times. |
| 💾 **Crash recovery** | Projects and tasks are saved in SQLite. After a crash, `/plan` resumes where it stopped. |
| 🔐 **Least-privilege tools** | Each task type gets only the tools it needs. Only `test` and `integrate` tasks can run shell commands. |
| 🧩 **Skills and MCP** | Add expertise as `SKILL.md` files, and external tools (GitHub, filesystem, …) as MCP servers, without code changes. |
| 💬 **Persistent memory** | Conversations are saved per session and summarised automatically when they grow long. |
| 📈 **Observability** | Every model and tool call can be traced in LangSmith. |

---

<a id="demo"></a>

## 🎬 Demo

Asked about a sample task-management project: *"When the scheduler materializes a recurring task, does it go through the same permission, billing, and notification checks as `TaskService.create_task`?"*

### 1. The agent searches the codebase

It runs one broad search, reads the results, then fires **three targeted searches in parallel**: notifications, permissions and billing. All three are logged at the same millisecond.

![Agent running a search, then three parallel searches](static/cache_miss-1.png)

### 2. The answer, grounded in the code

![Formatted answer with file and function references](static/cache_miss-2.png)

### 3. The same question again: semantic cache hit

![Semantic cache hit returning the answer in 0.42 seconds](static/cache_hit.png)

### 4. Every step traced in LangSmith

Each model call and tool call of the cache-miss run, with timing and token counts. The second AI message holds the three parallel `search_codebase` calls.

![LangSmith trace of the cache-miss run](static/tracing.png)

### 5. Inside the semantic cache (Redis)

Each entry stores the question, its embedding, the answer, the model and the repo, with a 24-hour TTL.

![Cached answer in Redis Insight](static/redis.png)

### 📊 Measured on this run

| | Cache miss (full agent run) | Cache hit |
|---|---|---|
| ⏱️ Time | 13.06 s | **0.42 s** (~30× faster) |
| 🔢 Chat-model tokens | 27.9K | **0** (one embedding lookup) |
| 💵 Cost | ~$0.08 | **~$0** |
| 🔁 Model calls / searches | 4 / 4 | 0 / 0 |

---

<a id="tech-stack"></a>

## 🧰 Tech stack

| Layer | Technology |
|---|---|
| Agents and orchestration | LangChain `create_agent`, LangGraph, `SummarizationMiddleware` |
| Models | OpenAI GPT-5.5 (agents, planner), GPT-4o-mini (judge), `text-embedding-3-small`. Anthropic models are also supported. |
| Code parsing | tree-sitter (`tree-sitter-languages`) |
| Vector store | ChromaDB (default), Qdrant (dense or hybrid BM25, optional) |
| Semantic cache | Redis Stack + RedisVL (HNSW, cosine) |
| Persistence | SQLite: chat checkpoints (`AsyncSqliteSaver`) and the task store (WAL mode) |
| Tools | Model Context Protocol (`langchain-mcp-adapters`), SKILL.md skills, sandboxed file and shell tools |
| File watching | watchdog |
| Terminal UI | Rich |
| Observability | LangSmith |

---

<a id="getting-started"></a>

## 🚀 Getting started

### Prerequisites

| Requirement | Why |
|---|---|
| **Python 3.12** | Required by the project (`>=3.12,<3.13`) |
| **[Poetry](https://python-poetry.org/docs/#installation)** | Dependency management |
| **Node.js 18+** | `npx` starts the GitHub and filesystem MCP servers |
| **Docker** *(recommended)* | Runs Redis Stack for the semantic cache |
| **OpenAI API key** | Models and embeddings |

### 1. Clone and install

```bash
git clone https://github.com/Hritik0607/agentic-coding-assistant.git
cd agentic-coding-assistant

poetry config virtualenvs.in-project true   # keep the virtual env in ./.venv
poetry install
```

### 2. Add your keys

```bash
cp .env.example .env
```

Then fill in `.env`:

```dotenv
OPENAI_API_KEY=sk-...

# Optional: GitHub tools via the GitHub MCP server
GITHUB_TOKEN=ghp_...

# Optional: tracing
LANGSMITH_TRACING="true"
LANGSMITH_API_KEY=lsv2_...
```

> The `.env` file stays in the assistant's own folder. It is read from there, whichever project you run the assistant in.

### 3. Start Redis Stack (for the semantic cache)

```bash
docker run -d --name redis-stack -p 6379:6379 -p 8001:8001 redis/redis-stack:latest
```

Redis Insight opens at **http://localhost:8001**, where you can browse cached answers under `cache:*`.

> Redis is optional. If it isn't running, the assistant prints `Semantic cache: disabled` and works without the cache. The cache needs Redis with vector search: Redis Stack, or Redis 8 and later.

### 4. Run it inside any project

The assistant works on the **folder you start it in**.

```bash
# macOS / Linux
source /path/to/agentic-coding-assistant/.venv/bin/activate
# Windows (PowerShell)
& "C:\path\to\agentic-coding-assistant\.venv\Scripts\Activate.ps1"

cd /path/to/your/project
agentic_coding_assistant
```

On first start it indexes the project and prints:

```
LLM: openai / gpt-5.5
Embedder: openai / text-embedding-3-small
Semantic cache: enabled (threshold=0.85)
Session: 3f2c...
✓ Ready
```

> 💡 The assistant keeps its data in a `.coding_assistant/` folder inside your project: the index, chat memory, tasks and skills. Add it to that project's `.gitignore`.

---

<a id="usage"></a>

## 💻 Usage

| Command | What it does |
|---|---|
| `/ask <question>` | Ask anything about the codebase. Answers cite files and functions. |
| `/plan <goal>` | Plan a multi-step change, approve it, then let task agents build it |
| `/task_status` | Progress table for the current plan |
| `/reindex` | Re-index the project and clear its cached answers |
| `/show_index` | Inspect the stored chunks |
| `/new_session` | Start a fresh conversation |
| `/switch <session_id>` | Resume an earlier conversation |
| `/session` | Show the current session ID |
| `/exit` | Quit |

### Example: asking questions

```text
> /ask Where is the billing limit checked, and what happens when it is exceeded?
> /ask Trace a request from main() to the database layer
> /ask Which services send notifications, and through which adapters?
```

### Example: building with `/plan`

```text
> /plan Add CSV export to the reporting service with unit tests
```

1. The planner creates tasks of type `design`, `implement`, `test`, `review`, `integrate` or `configure`, each with dependencies, acceptance criteria and output files.
2. You choose **[A]pprove**, **[M]odify** a task, or **[R]eject** and give feedback for a new plan.
3. The orchestrator runs tasks in dependency order. Each task gets a fresh agent with only the tools its type allows.
4. The judge scores each result from 0 to 10. Scores of 6 or more pass; anything lower is retried, up to 3 attempts.
5. Generated files are re-indexed, so you can `/ask` about them straight away.

---

<a id="configuration"></a>

## ⚙️ Configuration

Settings are in [`agentic_coding_assistant/config.yaml`](agentic_coding_assistant/config.yaml):

```yaml
llm:
  provider: openai              # openai | anthropic
  model: gpt-5.5
  judge_model: gpt-4o-mini      # cheaper model, used only for judging tasks

embeddings:
  provider: openai              # openai | huggingface
  model: text-embedding-3-small
  dims: 1536

vector_store:
  provider: chroma              # chroma | qdrant

rag:
  mode: semantic                # semantic | hybrid (hybrid needs qdrant)

semantic_cache:
  enabled: true
  redis_url: redis://localhost:6379
  threshold: 0.85               # minimum cosine similarity for a cache hit

memory:
  summarize_at_tokens: 4000     # summarise the chat once it passes this size
  keep_last_messages: 20
```

To use Qdrant, set `vector_store.provider: qdrant` and add `QDRANT_URL` and `QDRANT_API_KEY` to `.env`.

---

<a id="extending"></a>

## 🧩 Extending

### Add a skill

Skills are reusable instructions that the agent loads when a question needs them. Create `.coding_assistant/skills/<name>/SKILL.md` in your project:

```markdown
---
name: python_debug
description: Debug Python errors and tracebacks
when_to_use: error, traceback, exception
---
You are an expert Python debugger. Follow these steps...
```

On startup the agent sees the name and description of every skill, and calls `load_skill` to read the full instructions when relevant. Optional `scripts/`, `templates/` and `resources/` folders can sit next to `SKILL.md`.

### Add an MCP server

Add an entry to [`agentic_coding_assistant/agentic_mcp_servers.json`](agentic_coding_assistant/agentic_mcp_servers.json). `${VAR}` values are filled in from the environment, and `${CWD}` is the folder the assistant was started in.

```json
{
  "mcp_servers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "${CWD}"],
      "transport": "stdio"
    }
  }
}
```

The server's tools become available to the `/ask` agent on the next start.

### Switch model provider

Set `llm.provider: anthropic` and a Claude model name in `config.yaml`, then add `ANTHROPIC_API_KEY` to `.env`.

---

<a id="how-it-works"></a>

## 🔬 How it works

<details>
<summary><b>Indexing pipeline</b></summary>
<br>

- **Parsing:** source files are parsed with tree-sitter, and each top-level function or class becomes one chunk with its name, type, file and line range. Markdown, YAML, JSON, TOML and text files are split into 50-line windows with a 10-line overlap.
- **Skipping unchanged files:** each chunk stores its file's modified time, so a full scan only re-embeds files that changed and removes chunks for deleted files.
- **Live updates:** a watchdog observer re-indexes saved files after a 1.5 s pause (editors often write a file several times) and clears that repo's cached answers.
- **Supported languages:** Python, JavaScript (incl. JSX), TypeScript (incl. TSX), Java, Go, Rust, C, C++, C#, Ruby, PHP, Swift, Kotlin and Bash.

</details>

<details>
<summary><b>Agentic RAG loop</b></summary>
<br>

Unlike classic RAG, which runs one search before calling the model, the model here decides when to search:

```
question → model ──tool call──▶ search_codebase (top 5 chunks) ──┐
              ▲                                                  │
              └──────────── results added to the conversation ◀──┘
           model replies without a tool call → final answer
```

A LangGraph loop keeps calling the model until it answers without requesting a tool. The model can request several tool calls in one turn, and they run in parallel.

</details>

<details>
<summary><b>Semantic cache</b></summary>
<br>

- **Lookup:** the question is embedded and compared with earlier questions in a Redis HNSW index using cosine similarity. A match scoring **≥ 0.85** for the same repo and model returns the stored answer without calling the agent.
- **Storage:** after a miss, the new answer is stored with a 24-hour TTL.
- **Invalidation:** cached answers for a repo are cleared on `/reindex` and whenever the file watcher sees a change, so answers don't outlive the code they describe.

</details>

<details>
<summary><b>Plan engine</b></summary>
<br>

- **Planning:** the planner returns a structured plan (Pydantic) with typed tasks, dependencies, acceptance criteria, output files, estimates and risks.
- **Storage:** tasks are stored in SQLite (WAL mode) and move through `pending → in_progress → completed`. A failed attempt goes back to `pending` while retries remain, then to `failed`. A task whose dependency failed becomes `blocked`.
- **Execution:** the orchestrator runs ready tasks in parallel batches, in dependency order. The batch size is set by the orchestrator's `max_concurrent` parameter. Each task agent receives the outputs of the tasks it depends on.
- **Recovery:** after a crash, the recovery manager resets interrupted tasks so they run again, within the retry limit.
- **Safety:** shell commands time out after 30 s, and known destructive commands are blocked.

</details>

---

<a id="project-structure"></a>

## 📁 Project structure

```
agentic_coding_assistant/
├── main.py                    # Terminal loop, startup, command routing
├── config.yaml                # Models, stores, cache, memory settings
├── agentic_mcp_servers.json   # MCP server definitions
├── agent/                     # /ask agent: factory, query handling, search_codebase tool
├── cache/                     # Redis semantic cache
├── context/
│   ├── indexers/              # tree-sitter parser, Chroma/Qdrant indexers, file watcher
│   └── retrievers/            # Semantic and hybrid retrieval
├── tasks/                     # /plan: planner, approval, orchestrator, executor + judge, recovery, SQLite store
├── tools/                     # File and shell tools for task agents
├── skills/                    # SKILL.md registry and load_skill tool
├── mcp/                       # MCP client and config loader
├── memory/                    # Sessions, checkpoints, summarisation
├── llm/                       # Model and embedder factory
└── observability/             # Logging
static/                        # README images
```

---

<a id="roadmap"></a>

## 🗺️ Roadmap

- [ ] Line-numbered search results, for exact line citations
- [ ] Start each `/plan` task as soon as its dependencies finish, instead of in batches
- [ ] Keep the Qdrant index in sync with the file watcher
- [ ] Test suite and CI
- [ ] Per-session cache scoping

---


