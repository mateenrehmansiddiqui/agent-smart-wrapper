# 💬 The Smart Wrapper

A multi-turn conversational web app built on Claude (Anthropic API), designed to make the mechanics of LLM context and memory management explicit and observable — rather than hiding them behind a polished chat UI.

This is **Capstone Project 1** of a structured, from-scratch AI Agents learning roadmap, built with a strict "no vibe-coding" constraint: every line was written with a full understanding of *why* it's there, not copy-pasted from a tutorial.

---

## Features

- **Multi-turn conversation** with Claude, powered by a manually managed conversation history array (no framework abstracting away how context actually works)
- **Live token counting** using Anthropic's `count_tokens` endpoint, with a proactive context-window warning before the hard 200k-token limit is ever hit
- **Configurable system prompt**, set before a conversation begins and locked once the conversation starts (to avoid silently corrupting an in-progress conversation's context)
- **Full exchange logging** — every user/assistant exchange is appended to a per-conversation `.jsonl` log file in real time, including per-exchange token usage
- **Session cost/usage stats** displayed live in the sidebar

---

## Why This Project Exists

Most chat UIs make LLM "memory" feel like magic. It isn't — it's an illusion created by re-sending the entire conversation history on every single API call. This project was built specifically to make that mechanism, and its real engineering consequences (cost growth, context limits, the need for explicit warnings), fully visible and hands-on rather than abstracted away.

---

## Architecture

The project is deliberately split into three files, each with a single, isolated responsibility:

```
smart_wrapper/
├── app.py            # Streamlit UI layer — orchestrates, displays, never
│                      #   implements conversation or logging logic itself
├── conversation.py    # The Conversation "engine" — messages array, API
│                      #   calls, token counting. Framework-agnostic;
│                      #   knows nothing about Streamlit.
├── logger.py          # Isolated, stateless logging utility (JSONL,
│                      #   append-only). Knows nothing about the other files.
├── logs/              # Generated conversation logs (one file per session)
├── requirements.txt
└── .env               # ANTHROPIC_API_KEY (not committed)
```

This separation of concerns means `conversation.py` could power a CLI or a Slack bot tomorrow with zero changes — the UI layer is fully replaceable.

---

## Setup

```bash
# Clone and enter the project
git clone <your-repo-url>
cd smart_wrapper

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Add your Anthropic API key
echo "ANTHROPIC_API_KEY=your_key_here" > .env

# Run the app
streamlit run app.py
```

You'll need an [Anthropic API key](https://console.anthropic.com) with billing enabled.

---

## Tech Stack

- **Python 3**
- **Streamlit** — UI layer and session state management
- **Anthropic API** (`claude-haiku-4-5`) — conversation + token counting
- **python-dotenv** — environment variable management

---

## Known Limitations / Open Design Questions

- The context-limit warning is currently informational only — crossing the threshold does not yet block input, auto-trim history, or gracefully catch a real API overflow error. This is a deliberate, documented open item for further iteration (sliding-window truncation vs. summarization vs. hard-blocking are the candidate strategies).
- Single conversation per session — no persistence/resume of past conversations from the UI (though full logs are saved to disk).

---

## Part of a Larger Learning Journey