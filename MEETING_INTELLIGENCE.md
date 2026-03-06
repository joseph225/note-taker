# Meeting Intelligence Agent — Project Brief

## Webinar context

This project is the demo for the **"How to build your own AI meeting assistant — Step by step"** webinar.

The key narrative is:

> Every company has too many meetings. Decisions get made verbally, action items live in people's heads, and follow-ups fall through the cracks. A meeting intelligence agent reads the transcript after the call, extracts every action item, assigns it to the right person, opens a task in the project tracker, and drafts the follow-up email — all running locally, so confidential discussions never leave the building.


---

## What the agent does

The user pastes or points to a meeting transcript. The agent then:

1. Reads the audio file and generate the transcript
2. Identifies every action item mentioned
3. Looks up each owner in the local team directory to get their email
4. Creates a task record for each action item (written to a local JSON file)
5. Drafts and "sends" a follow-up email to all participants (appended to a log file)
6. Saves a structured markdown summary to disk

All side effects are local files — no external APIs, no cloud services.

---

## Architecture



- The project name and CLI entry point
- The `SYSTEM_PROMPT` in `context.py`
- The tools in `tools.py` (replace coding tools with meeting intelligence tools)
- The sample data files under `data/`

Everything else — the agentic loop, dual-backend LLM abstraction, context compaction, CLI flags — is identical. Copy it verbatim and adapt.

### File tree

```
examples/meeting-intelligence-agent/
├── pyproject.toml
├── README.md
├── .env.example
├── start_model.sh                     # llama.cpp server launch helper
├── data/
│   ├── team_directory.json            # mock team contact info (checked in)
│   ├── sample_transcript.txt          # example transcript for the demo (checked in)
│   ├── tasks.json                     # created by the agent at runtime
│   └── summaries/                     # meeting summary .md files saved by the agent
├── src/
│   └── meeting_intelligence/
│       ├── __init__.py
│       ├── main.py                    # CLI (click), 
│       ├── agent.py                   # agentic loop
│       ├── transcribe.py                   # agentic loop 
│       ├── config.py                  # Config dataclass 
prefix to MIA_
│       ├── context.py                 # ContextManager (copy) + new SYSTEM_PROMPT
│       ├── tools.py                   # 5 meeting intelligence tools (new)
│       └── llm/
│           ├── __init__.py            # get_llm_client factory 
│           ├── base.py                # LLMResponse + LLMClient protocol 
│           ├── anthropic_client.py    
│           └── llama_client.py       
│           └── gemini_client.py        
```

---



### Live demo sequence

**Step 1 — Show the transcript**
```bash
cat data/sample_transcript.txt
```
_Talk through: "This is a 30-minute meeting. 7 people, lots of decisions. Who remembers what they need to do by Monday?"_

**Step 2 — Run the agent (Anthropic backend, interactive)**
```bash
uv run mia
> Process the meeting transcript in data/sample_transcript.txt
```
Watch the agent call tools in sequence and narrate each one.

**Step 3 — Show the outputs**
```bash
cat data/tasks.json
cat data/summaries/*.md
cat data/sent_emails.log
```

**Step 4 — Switch to local model**
```bash
# In a second terminal, if the model is running:
uv run mia --backend local --model models/LFM2-24B-A2B-Q4_K_M.gguf
> Process the meeting transcript in data/sample_transcript.txt
```
_Talk through: "Same agent, same tools, same output — but the transcript never leaves this laptop."_

**Step 5 — Non-interactive mode (automation story)**
```bash
uv run mia --backend local -p "Process data/sample_transcript.txt and save the summary as sprint-42.md"
```
_Talk through: "This is how you'd plug it into a cron job or a Zoom webhook."_

---

## Key teaching moments

| Moment | What to explain |
|---|---|
| Agent calls `read_transcript` first | "The model decides to read the file before doing anything — we didn't tell it to, that's the system prompt guiding it" |
| Agent calls `lookup_team_member` for each owner | "It's enriching the data — connecting names to real email addresses from your internal directory" |
| Agent calls `create_task` 7 times in a row | "This is the inner loop — the model loops until there's nothing left to do" |
| Tool result feeds back into next turn | "Tool output is just another message in the conversation — that's the whole trick" |
| Switch to local model, same output | "Privacy by default: swap one environment variable, the model runs on your hardware" |
| `-p` flag for non-interactive | "This is what connects to your Zoom webhook, your email parser, your cron job" |

---

## Extension ideas (if time permits or for follow-up)

- **RAG over past summaries**: add a `search_past_meetings(query)` tool that does keyword search over the `summaries/` directory, so the agent can reference decisions made in previous meetings
- **Calendar integration**: add a `schedule_followup(attendees, date, agenda)` tool that writes to a local `.ics` file
- **Slack mock**: replace `send_email` with `post_to_slack_channel(channel, message)` that writes to a log — same implementation, more relatable for tech audiences
- **Multi-meeting batch mode**: process a whole folder of transcripts and produce a weekly digest
