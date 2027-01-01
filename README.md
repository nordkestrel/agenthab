![AgentHab — two coding agents passing a task between them](docs/assets/cover-en.svg)

[По-русски](README.ru.md) · [Agent setup](docs/agents.md) · [Command reference](docs/commands.md) · [Example handoff](examples/handoff.md)

**Start a fix in Claude Code and finish it in Codex without copying the chat.** AgentHab stores the goal, the latest findings and the next step in Markdown files in your project. Any coding agent with shell access to the same folder can pick up the task.

Imagine a CSV exporter turning the postal code `00701` into `701`. Claude Code spots the conversion and pauses. Codex reads the note, takes the task and submits a fix. A reviewer checks the exported file before closing the task.

![Claude Code pauses task 1. Codex reads the note, claims the task and submits it. A reviewer approves.](docs/assets/handoff-en.gif)

*Real CLI output, shortened for clarity. The agent sessions and test results are illustrative. AgentHab does not launch models.* [Read the steps as text](#set-up-a-real-project)

One Python file. No account, API key, daemon or third-party packages. Works in a shared local directory on macOS, Linux or WSL with Python 3.9+.

## Try it without changing your project

```sh
git clone https://github.com/nordkestrel/agenthab.git
cd agenthab
python3 agenthab.py demo
```

The demo simulates a handoff in a temporary directory. No model is called. Read the script before using it with your own projects.

## Set up a real project

From the cloned directory, put the executable on your PATH. These commands leave an existing installation alone.

```sh
mkdir -p "$HOME/.local/bin"
cp -n agenthab.py "$HOME/.local/bin/agenthab"
export PATH="$HOME/.local/bin:$PATH"
agenthab --version
```

The export applies to this shell. For other sessions, add the directory to your PATH or use the full executable path. Alternatively run `python3 /path/to/agenthab.py` in place of `agenthab`.

Change to the project you want to work on. Run the following in a fresh workspace. In an existing workspace, substitute the ID printed by `add`.

```sh
agenthab init
agenthab add planner "Preserve leading zeros" "CSV export must keep postal code 00701."
agenthab claim 1 claude-1
agenthab pause 1 claude-1 "Found an integer cast. Next: test a five-digit string."
```

Start a **new session in the same directory**. Ask it to read the brief and inspect the actual diff before claiming the task.

```sh
agenthab brief 1
agenthab claim 1 codex-2
```

After implementing and testing the fix, record what actually happened. The following evidence is fictional.

```sh
agenthab submit 1 codex-2 "Kept string values. CSV round-trip test passed."
agenthab brief 1
agenthab approve 1 reviewer-3 "Reopened the exported file and verified 00701."
```

Found a regression? Use `return` instead of `approve` to send the task back with a concrete next step. [See the review loop and recovery procedure](docs/commands.md).

## See who is working on what

`agenthab list` shows each task and its current status. For example, the first task below is ready for another session. The second already has an owner.

```text
$ agenthab list
1 · Preserve leading zeros  [paused]
2 · Document the CSV schema  [active] (codex-2)
3 · Test empty exports  [review] (gemini-1)
```

## What is shared?

| File inside `.agenthab/` | Purpose |
| --- | --- |
| `CONTEXT.md` | Edit once to explain project conventions, boundaries and test commands. |
| `1.md`, `2.md`, … | A goal, current state and chronological notes for each task. |
| `.gitignore` | Keeps newly created local notes out of ordinary Git adds. |

`list` builds an index on demand. `brief` combines the shared context with one task. Two simultaneous claims for the same task produce one winner. A stopped agent never loses its claim on a timer.

## Boundaries

- AgentHab records what people and tools tell it. It cannot run other agents, verify an assertion, apply code, or enforce file ownership.
- Labels are conventions. Anyone with workspace access can edit the files or use another label. Review actual changes and test results.
- Use one trusted local checkout. Separate clones, worktrees, network drives and cloud-synced copies do not share a reliable lock.
- Notes are plaintext. Keep secrets and personal data out of notes and shell arguments. Your AI client may send context it reads to its provider. Git ignore rules are not access controls.

[Report a bug or contribute](CONTRIBUTING.md) · [Release notes](docs/CHANGELOG.md) · [MIT license](LICENSE)
