# Copilot CLI Assistant

A lightweight desktop GUI that wraps the [GitHub Copilot CLI](https://docs.github.com/en/copilot/github-copilot-in-the-cli) in a dark-themed Tkinter window, making it easy to query Copilot without leaving your desktop environment.

![Copilot CLI Assistant demo](resources/copilotcli.gif)

---

## Overview

This is a **proof-of-concept (POC)** that demonstrates how to drive the Copilot CLI programmatically from a Python desktop application. The app spawns `copilot -p <prompt>` as a subprocess, captures the response, sanitizes the output, and displays it in a scrollable chat-style panel — all without blocking the UI.

### Key features

- **Dark-themed GUI** built with Tkinter — no external UI framework required.
- **Non-blocking execution** — Copilot runs on a background thread so the interface stays responsive.
- **Optional path context** — Toggle "Include path" to attach a file or directory to the query via `--add-dir` / `--allow-all-tools`, letting Copilot reason over local files (e.g. `data/commands.json`).
- **Output sanitization** — Raw CLI output is stripped of excess whitespace before display.
- **Session history** — The full conversation is written to a temporary file during the session and cleaned up automatically on exit.

---

## Project structure

```
copilot_cli_assistant/
├── main.py                  # Entry point
├── app/
│   ├── copilot_runner.py    # Subprocess wrapper for the Copilot CLI
│   ├── prompt_builder.py    # Builds the prompt string (with optional path preamble)
│   └── sanitizer.py         # Cleans raw CLI output for display
├── ui/
│   ├── window.py            # Main application window (CopilotApp)
│   ├── input_panel.py       # Multi-line text input + submit button
│   ├── output_panel.py      # Scrollable response display
│   ├── controls_row.py      # "Include path" checkbox + path entry
│   ├── status_bar.py        # Animated busy indicator
│   └── theme.py             # Color and font constants
├── data/
│   └── commands.json        # Sample command definitions used as context
└── resources/
    └── copilotcli.gif       # Demo animation
```

---

## Prerequisites

| Requirement | Notes |
|---|---|
| Python 3.11+ | Tkinter is included in the standard library |
| GitHub Copilot CLI | Must be installed and available on your `PATH` as `copilot` |
| Active Copilot subscription | Required by the CLI |

To verify the CLI is available:

```bash
copilot --version
```

---

## Getting started

1. **Clone the repository**

   ```bash
   git clone <repo-url>
   cd copilot_cli_assistant
   ```

2. **Run the app**

   **Windows (PowerShell):**
   ```powershell
   .\run.ps1
   ```
   or
   ```powershell
   python main.py
   ```

   **macOS / Linux** (after `chmod +x main.py`):
   ```bash
   ./main.py
   ```

3. **Ask a question** — type your prompt in the input box and press **Enter** or click **Submit**.

4. **Attach a file for context** — check "Include path" and set the path to any file or directory you want Copilot to reference when answering.

---

## How it works

```
User input
    │
    ▼
prompt_builder.build_prompt()
    │  Optionally prepends a file/path preamble
    ▼
copilot_runner.run_copilot()
    │  Spawns: copilot -p "<prompt>" [--add-dir <path>] --silent --no-color
    │  Runs on a background thread (120 s timeout)
    ▼
sanitizer.clean_output()
    │  Strips whitespace / collapses blank lines
    ▼
OutputPanel.append()
    │  Renders query + answer in the scrollable display
    ▼
Session history (temp file, deleted on close)
```

---

## Building a standalone executable (Windows)

You can package the app into a single `.exe` using [PyInstaller](https://pyinstaller.org) — no Python installation required on the target machine.

1. **Install PyInstaller** (once):

   ```powershell
   pip install pyinstaller
   ```

2. **Build:**

   ```powershell
   .\build.ps1
   ```

   The script calls PyInstaller with the correct flags and bundles `data/commands.json` and `resources/`. The finished binary lands at:

   ```
   dist\CopilotCLIAssistant.exe
   ```

3. **Run:**

   ```powershell
   .\dist\CopilotCLIAssistant.exe
   ```

> **Note:** The exe still requires the GitHub Copilot CLI (`copilot`) to be on the system `PATH` — it only bundles the Python app, not the CLI itself.

---

## Limitations

- This is a POC — error handling is minimal and there is no authentication flow built in (the CLI handles auth).
- The subprocess approach adds latency compared to a direct API integration.
- History is not persisted across sessions.
