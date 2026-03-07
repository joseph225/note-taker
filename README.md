# Meeting Intelligence Agent

A local AI agent that reads meeting transcripts and turns them into structured outputs: action items, a markdown summary, and a follow-up email. Runs entirely on your hardware. Your personal or private data is not shared with any model provider.

```mermaid
flowchart LR
    A["Meeting transcript\nUser request"] --> B[LLM]
    B -- tool call --> C
    C -- tool result --> B
    B -- done --> D["tasks.json\nsummary.md\nsent_emails.log"]

    subgraph C[Tools]
        direction TB
        t1[read_transcript]
        t2[lookup_team_member]
        t3[create_task]
        t4[save_summary]
        t5[send_email]
    end
```

## Table of contents

- [What it does](#what-it-does)
- [Setup](#setup)
- [Usage](#usage)
- [Demo outputs](#demo-outputs)
- [Configuration](#configuration)

## What it does

Given a meeting transcript, the agent:

1. Reads the audio and creates the transcript file
2. Identifies every action item (owner, due date, description)
3. Looks up each owner in the local team directory
4. Creates a task record for each action item (`data/tasks.json`)
5. Saves a structured markdown summary (`data/summaries/`)
6. Drafts and "sends" a follow-up email (`data/sent_emails.log`)

## Setup

**1. Install llama.cpp** (provides `llama-server`):

```bash
# macOS
brew install llama.cpp

**2. Install Python dependencies:**

```bash
cd meeting-intelligence-agent
uv sync
```

## Usage

**Non-interactive mode:**

```bash
 uv run mia \
  --backend gemini \
  --model gemini-3-flash-preview \
  --audio data/hunar_audio.mp3         
```


## Demo outputs


```bash
cat data/tasks.json          # structured task records
cat data/summaries/*.md      # markdown meeting summary
cat data/sent_emails.log     # follow-up email log
```

## Configuration

| Environment variable    | Default                      | Description                        |
|-------------------------|------------------------------|------------------------------------|
| `MIA_LOCAL_BASE_URL`    | `http://localhost:8080/v1`   | llama.cpp server URL               |
| `MIA_LOCAL_MODEL`       | `local`                      | Model name or HuggingFace path     |
| `MIA_LOCAL_CTX_SIZE`    | `32768`                      | Context window size                |
| `MIA_LOCAL_GPU_LAYERS`  | `99`                         | GPU layers to offload (0 = CPU)    |





## Switching to a local model

The assistant supports [llama.cpp](https://github.com/ggerganov/llama.cpp) as a local backend via its OpenAI-compatible server.

Pass `--backend local` and `--model` to select the model. The llama-server is started and stopped automatically.

**From a HuggingFace repo** (downloaded and cached on first run):

```bash
uv run lca --backend local --model LiquidAI/LFM2-24B-A2B-GGUF:Q4_0
uv run lca --backend local --model unsloth/Qwen3.5-27B-GGUF:Q4_0
```

If the repo requires authentication, set `HF_TOKEN` in your environment or `.env` file.

**From a local GGUF file:**

```bash
uv run lca --backend local --model /path/to/model.gguf
```

**Non-interactive mode** works the same way:

```bash
uv run lca --backend local --model LiquidAI/LFM2-24B-A2B-GGUF:Q4_0 -p "What does agent.py do?"
```

If you prefer to manage the llama-server yourself, omit `--model` and the assistant will connect to the already-running server:

```bash
# terminal 1 — start server manually
llama-server -hf LiquidAI/LFM2-24B-A2B-GGUF:Q4_0 --port 8080

# terminal 2 — connect without auto-start
uv run lca --backend local
```