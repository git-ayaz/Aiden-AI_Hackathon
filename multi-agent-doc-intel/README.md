# Multi-Agent Document Intelligence System

> **AidenAI Hackathon 2026 — Problem Statement 1: AutoGen / Multi-Agent AI (Advanced)**

A multi-agent AI system that processes long, unstructured documents and produces structured intelligence through three coordinated autonomous agents.

## Architecture

```
┌─────────────┐
│  Input Doc   │
└──────┬──────┘
       ▼
┌──────────────────────────────────────────┐
│           ORCHESTRATOR (Coordinator)      │
│                                          │
│  ┌─────────┐  ┌──────────┐  ┌────────┐  │
│  │ Chunker │  │ Context  │  │ Output │  │
│  │         │  │ Manager  │  │ Aggreg │  │
│  └─────────┘  └──────────┘  └────────┘  │
│       │            │             │        │
│       ▼            ▼             ▼        │
│  ┌─────────┐  ┌──────────┐  ┌────────┐  │
│  │ Summary │→ │  Action  │→ │  Risk  │  │
│  │  Agent  │  │  Agent   │  │ Agent  │  │
│  └─────────┘  └──────────┘  └────────┘  │
└──────────────────────────────────────────┘
       │
       ▼
┌─────────────┐
│  JSON Output │
└─────────────┘
```

## Agents

| Agent | Role | Output |
|-------|------|--------|
| **Summary Agent** | Concise summary preserving intent, constraints, decisions | `summary` + `document_metadata` |
| **Action Agent** | Structured task extraction with owners, deadlines, deps | `action_items[]` |
| **Risk Agent** | Unresolved questions, assumptions, risks | `open_questions[]` + `risks[]` |

## Setup

```bash
# 1. Clone and enter project
cd multi-agent-doc-intel

# 2. Create virtual environment
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure API key
#    Edit .env and set your OpenAI API key
nano .env
```

## Usage

### Web UI (recommended)

```bash
streamlit run app.py
```

Opens at **http://localhost:8501**. Paste text, upload a `.txt` file, or load the sample document.

### CLI

```bash
# Run with the sample meeting transcript
python main.py

# Run with a custom document
python main.py path/to/your/document.txt
```

## Output

The system produces a unified JSON containing:
- **summary** — concise document summary
- **document_metadata** — title, type, word count, participants
- **action_items** — tasks with owner, deadline, priority, dependencies
- **open_questions** — unresolved items with context and impact
- **risks** — categorized risks with severity and mitigation

## Tech Stack

- **Framework**: CrewAI
- **LLM**: GPT-4o (OpenAI)
- **Language**: Python 3.10+
- **Validation**: JSON Schema
