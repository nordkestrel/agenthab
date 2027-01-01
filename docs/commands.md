# Command reference

Run commands in the directory containing `.agenthab/`. AgentHab does not search parent folders. Use `agenthab COMMAND --help` for the argument order.

| Command | Effect |
| --- | --- |
| `demo` | Run an isolated, simulated handoff. |
| `init` | Create the local workspace. Refuse an existing one. |
| `list` | Print task numbers, titles, states and current owners or submitters. |
| `brief ID` | Read project context, next action and task history. |
| `add LABEL "title" "goal"` | Open a task with a measurable outcome. |
| `claim ID LABEL` | Reserve an open or paused task. |
| `note ID LABEL "message"` | Append a question, answer or observation to any unfinished task. |
| `pause ID LABEL "next step"` | Release an active claim with a handoff. |
| `submit ID LABEL "evidence"` | Request review. Only the active session may submit. |
| `return ID LABEL "reason"` | Send a submission to paused for another pass. |
| `approve ID LABEL "evidence"` | Close a submission. Create a follow-up for later work. |
| `recover ID NEW --previous OLD "reason"` | Replace a stopped session after manual confirmation. |

Use positive task numbers. Labels are 1–48 ASCII letters, digits, periods, underscores or hyphens, beginning with a letter or digit. Titles are single lines up to 140 characters. Notes and goals accept one printable line up to 4,000 characters. Quote shell arguments carefully. Never paste untrusted commands into your shell.

## State model

```text
open ──claim──▶ active ──submit──▶ review ──approve──▶ done
                  │                  │
                pause              return
                  │                  │
                  ▼                  │
                paused ◀─────────────┘
                  │
                  └──claim──▶ active
```

Only the current label may pause or submit. A reviewer must use a label different from the last submitter. Labels do not prove identity. Ask a separate reviewer to rerun checks. No timers, automatic approvals or automatic deletion.

## Recovery

If a session crashed, check its process and working tree. Confirm with the owner that it has stopped. Inspect the last known state with `agenthab brief 1`. Then, for example:

```sh
agenthab recover 1 codex-4 --previous claude-1 "Owner confirmed the session stopped. Inspect pending changes."
```

The previous label must match the current owner. The recovery is recorded in the card. Never use recovery to interrupt an active agent.

## Storage and failure modes

Each card has a JSON metadata line inside an HTML comment, a Markdown title and a history of timestamped entries. Keep the metadata and title intact. The CLI uses an exclusive advisory directory lock and replaces one card at a time with a flushed temporary file. This coordinates cooperating local CLI processes. It cannot stop manual edits or guarantee durability after hardware failure.

A routine refusal exits with status 1. Invalid command syntax exits with status 2. Read the error and inspect the card before retrying. Back up the entire workspace before manual repair. Do not delete cards to recycle task IDs.

Git ignore rules do not cover files already tracked, forced adds or unrelated backup and sync tools. The workspace is not encrypted. Do not use shared writable directories controlled by untrusted users.
