# 🧠 LangGraph Core Practical

A hands-on, learn-by-building guide to **LangGraph**. It covers the core workflow patterns (sequential, parallel, conditional, iterative), subgraphs, human-in-the-loop, short-term and long-term memory with **PostgreSQL persistence**, and a **9-version chatbot** that gains a new feature in every version: UI, streaming, threading, database, observability, tools, MCP and RAG.

---

## 📖 About the Project

This repository is a step-by-step practical journey through **LangGraph**. Each folder focuses on one concept, so you can learn and run them one at a time.

- **Workflow patterns:** sequential, parallel, conditional and iterative graphs
- **Subgraphs:** graphs inside graphs
- **Human-in-the-Loop (HITL):** pause a graph and wait for human input or approval
- **Persistence:** save graph state using checkpointers
- **Short-term memory:** remember context within a conversation thread
- **Long-term memory:** remember information across conversations
- **Chatbot V1 to V9:** one chatbot that grows by adding a new feature in each version

**Short-term memory, long-term memory and persistence are demonstrated with PostgreSQL**, which runs in a Docker container started from the `docker-compose.yml` file included in this repo.

> 💡 **Tip:** At the top of every file you'll find a short description of what that file does. Read it before running the file.

---

## 🎯 What You'll Learn

- How to build LangGraph workflows: sequential, parallel, conditional and iterative
- How to compose larger systems with subgraphs
- How to add human approval steps with Human-in-the-Loop
- How persistence and checkpointers work in LangGraph
- The difference between short-term and long-term memory, and how to implement both with PostgreSQL
- How to build a full chatbot step by step: UI, streaming, threads, database, observability, tools, MCP and RAG
- How to run PostgreSQL locally using Docker

---

## 🛠 Tech Stack

| Component | Purpose |
|-----------|---------|
| **LangGraph** | Building stateful, graph-based workflows and agents |
| **LangChain** | LLM chains, prompts, tools and integrations |
| **Streamlit** | Chat user interface for the chatbot versions |
| **PostgreSQL** | Persistence and memory storage |
| **Docker** | Runs PostgreSQL as a container |
| **LangSmith** | Observability: tracing and debugging |
| **Groq** | Fast LLM inference |
| **Hugging Face** | Embedding models / model access |
| **Python** | Core language |

---

## 🤖 The 9 Chatbot Versions

The chatbot is built in 9 versions. **Each version adds one new feature** to the previous one. A description of what each version does is written at the top of its files.

| Version | Folder | What's new |
|---------|--------|------------|
| V1 | `Chatbot_V1` | The basic LangGraph chatbot |
| V2 | `Chatbot_V2_UI` | Streamlit chat user interface |
| V3 | `Chatbot_V3_Streaming` | Streaming responses |
| V4 | `Chatbot_V4_Threading` | Multiple conversation threads |
| V5 | `Chatbot_V5_Database` | Database persistence |
| V6 | `Chatbot_V6_Observability` | LangSmith tracing and observability |
| V7 | `Chatbot_V7_Tools` | Tool usage |
| V8 | `Chatbot_V8_MCP` | MCP (Model Context Protocol) integration |
| V9 | `Chatbot_V9_RAG` | RAG (chat with your documents) |

> **How to run a chatbot version:** run its **`Frontend.py`** file with **Streamlit**. `Backend.py` holds the chatbot logic and is used by the frontend, so you don't run it directly.

---

## ✅ Prerequisites

- **Python 3.10 or higher** — [Download Python](https://www.python.org/downloads/)
- **Git** — [Download Git](https://git-scm.com/downloads)
- **Docker Desktop** — [Download Docker Desktop](https://www.docker.com/products/docker-desktop/) (needed for PostgreSQL)
- Free accounts for the API services

---

## 🔑 Step 1: Get Your API Keys

You only need the keys for the services your chosen examples use. All of them have free tiers.

### 1️⃣ Groq API Key

1. Go to the [Groq Console](https://console.groq.com/) and sign up or log in.
2. Open the [API Keys page](https://console.groq.com/keys).
3. Click **Create API Key**, give it a name, and click **Submit**.
4. **Copy the key immediately.** It is shown only once.

### 2️⃣ Hugging Face API Token

1. Go to [Hugging Face](https://huggingface.co/join) and sign up or log in.
2. Open [Settings → Access Tokens](https://huggingface.co/settings/tokens).
3. Click **Create new token**, choose the **Read** type, name it, and click **Create token**.
4. Copy the token (it starts with `hf_`).

### 3️⃣ LangSmith API Key

1. Go to [LangSmith](https://smith.langchain.com/) and sign up or log in.
2. Open [LangSmith Settings](https://smith.langchain.com/settings) and go to **API Keys**.
3. Click **Create API Key**, choose **Personal Access Token**, name it, and click **Create**.
4. Copy the key immediately. It is shown only once.

---

## 📥 Step 2: Clone the Repository

```bash
git clone https://github.com/RiteshPatil2001/LangGraph-Core-Practical.git
cd LangGraph-Core-Practical
```

---

## ⚙️ Step 3: Create the `.env` File

In the **root folder** of the project, create a file named `.env` and paste this:

```env
GROQ_API_KEY=""
HUGGINGFACEHUB_API_TOKEN=""

LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT="https://aws.api.smith.langchain.com"
LANGCHAIN_API_KEY=""
LANGSMITH_AGENT_ID=""
LANGSMITH_AGENT_ENVIRONMENT="local"
```

Fill in each value with the keys from Step 1.

| Variable | Description |
|----------|-------------|
| `GROQ_API_KEY` | Your Groq API key |
| `HUGGINGFACEHUB_API_TOKEN` | Your Hugging Face access token |
| `LANGSMITH_TRACING` | Set to `true` to enable LangSmith tracing |
| `LANGSMITH_ENDPOINT` | LangSmith API URL (default for US region) |
| `LANGCHAIN_API_KEY` | Your LangSmith API key |
| `LANGSMITH_AGENT_ID` | Name of project on LangSmith |

> ⚠️ **Never commit your `.env` file or share your API keys.** Make sure `.env` is listed in your `.gitignore`.

---

## 🐘 Step 4: Set Up PostgreSQL with Docker

**Persistence, short-term memory and long-term memory** examples store data in **PostgreSQL**. Instead of installing PostgreSQL on your computer, you run it inside a Docker container. The repo already includes a ready-made `docker-compose.yml` file for this.

### 4.1 Install Docker Desktop

Download and install Docker Desktop: [https://www.docker.com/products/docker-desktop/](https://www.docker.com/products/docker-desktop/)

### 4.2 Launch Docker Desktop

Open **Docker Desktop** from the Start menu and wait until it shows that Docker is running.

### 4.3 Check that Docker is installed

```bash
docker --version
```

### 4.4 Start PostgreSQL

Make sure you are in the project root folder (where `docker-compose.yml` is), then run:

```bash
docker compose up -d
```

The `-d` flag runs the container in the background.

### 4.5 Check that the container is running

```bash
docker ps
```

You should see the PostgreSQL container listed with a status of **Up**.

### 4.6 Stop PostgreSQL when you're done

```bash
docker compose stop
```

Start it again any time with `docker compose up -d`.

> 💡 Start the container **before** running any example that uses persistence or memory (such as the `Persistance`, `Short_term_memory` and `Long_term_memory` folders and the database-backed chatbot versions).

---

## 🐍 Step 5: Create a Virtual Environment

**Windows (Command Prompt / PowerShell):**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

When it's active you'll see `(venv)` at the start of your terminal line.

---

## 📦 Step 6: Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Step 7: Run the Examples

### 🤖 Chatbot versions (V1 to V9): run with Streamlit

For each chatbot version, run its **`Frontend.py`** file using Streamlit. For example, to run the RAG chatbot:

```bash
streamlit run Chatbot_V9_RAG/Frontend.py
```

Other versions work the same way. Replace the folder name:

```bash
streamlit run Chatbot_V2_UI/Frontend.py
streamlit run Chatbot_V5_Database/Frontend.py
```

Streamlit opens the chatbot in your browser, usually at `http://localhost:8501`.

> If a chatbot version has no `Frontend.py`, run its Python file directly (for example `Chatbot_V1`, the basic version).

### 📄 All other folders: run the `.py` file directly

Workflows, subgraphs, HITL, persistence and memory examples are normal Python files. Run them directly:

```bash
python Sequential_workflow/<file_name>.py
python Parallel_workflow/<file_name>.py
python Conditional_workflow/<file_name>.py
python Iterative_workflow/<file_name>.py
python Subgraphs/<file_name>.py
python HITL-Human_In_The_Loop/<file_name>.py
python Persistance/<file_name>.py
python Short_term_memory/<file_name>.py
python Long_term_memory/<file_name>.py
```

Replace `<file_name>` with the actual file name in that folder.

### 📊 Viewing traces (Chatbot V6 and later)

If LangSmith tracing is enabled in your `.env`, open [LangSmith](https://smith.langchain.com/) to see the runs and traces from your chatbot.

---

## 🧰 Troubleshooting

| Problem | Fix |
|---------|-----|
| `docker` is not recognized | Install Docker Desktop, then close and reopen your terminal |
| `error during connect` or Docker daemon not running | Open Docker Desktop and wait until it shows Docker is running, then retry |
| Docker Desktop won't start on Windows | Enable virtualization in BIOS and make sure WSL 2 is installed ([Docker Desktop on Windows](https://docs.docker.com/desktop/setup/install/windows-install/)) |
| Port already in use (for example 5432) | Another PostgreSQL is running on your PC. Stop it, or change the port mapping in `docker-compose.yml` |
| Can't connect to the database | Run `docker ps` to confirm the container is **Up**. If not, run `docker compose up -d` |
| Container exits right away | Check the reason with `docker compose logs` |
| `ModuleNotFoundError` | Activate your virtual environment and re-run `pip install -r requirements.txt` |
| `Invalid API key` errors | Re-check the keys in `.env` and make sure there are no extra spaces |
| `streamlit` is not recognized | Activate your virtual environment first, then run the command again |
| No traces in LangSmith | Confirm `LANGSMITH_TRACING=true` and that `LANGCHAIN_API_KEY` is valid |
| `.env` not loading | Make sure the file is named exactly `.env` and sits in the project root |
| PowerShell blocks venv activation | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again |

---

## 🤝 Contributing

Suggestions and improvements are welcome. Feel free to open an issue or submit a pull request.

## ⭐ Support

If this repo helped you, please give it a star on GitHub!

---

**Author:** [Ritesh Patil](https://github.com/RiteshPatil2001)
