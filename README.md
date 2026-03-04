# Clara Automation – Zero Cost Production Version

A production-ready, zero-cost, fully local automation pipeline that converts transcripts and forms into structured Account Memos and AI Agent Specifications.

## 🚀 Architecture Explanation

The project uses a pure Python pipeline architecture adhering to the **Strategy Design Pattern**. It consists of two layers:
1. **Core Logic**: Storage, Logging, Database (Version Control), and the Pipeline Engine.
2. **Domain Logic**: Extraction rules, Merge logic, Diff generation, and Agent prompt building.

The `PipelineEngine` traverses through source directories and injects either `DemoStrategy` or `UpdateStrategy` based on the execution mode. State is heavily tracked via a local SQLite database (`db/accounts.db`).

## 🛠️ How to Run

Ensure you have Python 3.10+ installed.

1. **Add Transcript Data**:
   Place textual transcript files into the respective data folders:
   - `data/demo/` for new accounts.
   - `data/onboarding/` or `data/forms/` for existing accounts with updates.

2. **Run The Pipeline**:
   ```bash
   # Process all files in demo directory
   python scripts/batch_runner.py demo

   # Process all files in onboarding directory
   python scripts/batch_runner.py onboarding

   # Process all files in forms directory
   python scripts/batch_runner.py forms
   ```

## 📁 Output Structure Explanation

Outputs are deterministically structured in the `outputs/accounts/` directory.

```text
outputs/accounts/<account_id>/
│
├── v1/
│   ├── memo.json        # The fully extracted state
│   └── agent_spec.json  # The system prompt generated for the AI
│
├── v2/
│   ├── memo.json        
│   └── agent_spec.json  
│
└── changes_v2.json      # Structured diff mapping old vs new values during an update
```

## 💰 Zero-Cost Compliance

This tool utilizes exclusively built-in Python libraries (`sqlite3`, `pathlib`, `json`, `re`, `logging`). There are **no paid external APIs** and **no reliance on paid LLMs**. The extraction rules operate deterministically using fast regular expressions natively.

## ⚠️ Known Limitations

- **Rule-Based Extraction**: Currently relies heavily on regex heuristics. Highly unformatted transcripts could lead to missed entities mapping into the `questions_or_unknowns` tray.
- **Merge Conflicts**: Automatic merge logic always prioritizes non-empty new data over old data (`merge_engine.py`). Granular conflict resolution requires manual review of `changes_vX.json`.

## ⏭️ Production Improvements

- **Local LLMs**: Incorporate an open-source, local, quantized LLM (like Llama 3 via `ollama` or `llama.cpp`) to replace Regex for extraction, retaining zero-cost but increasing reliability.
- **Webhook Integration**: Hook the included `n8n_workflow.json` securely to a CRM payload.
- **Asynchronous Execution**: If processing vast thousands of transcripts, introduce `asyncio` batch iterations over the file I/O operations.
