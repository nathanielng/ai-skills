---
name: save-learnings
description: Extract and save important learnings from conversations to your Obsidian vault. Use when the user wants to save something they learned, store knowledge for later, or manage their learnings collection.
---

# Save Learnings — Obsidian Knowledge Capture

Extract and save important learnings to your Obsidian vault, organized by category with YAML frontmatter.

## Prerequisites

```bash
source ~/.venv/bin/activate
export OBSIDIAN_PATH="$HOME/Library/Mobile Documents/iCloud~md~obsidian/Documents/ObsidianVault"
```

## Usage

```bash
$PYTHON "$CLAUDE_SKILLS_DIR/save-learnings/save-learnings.py"              # Interactive
$PYTHON "$CLAUDE_SKILLS_DIR/save-learnings/save-learnings.py" --list       # List all
$PYTHON "$CLAUDE_SKILLS_DIR/save-learnings/save-learnings.py" --list --json
$PYTHON "$CLAUDE_SKILLS_DIR/save-learnings/save-learnings.py" --json       # Batch (stdin)
$PYTHON "$CLAUDE_SKILLS_DIR/save-learnings/save-learnings.py" --update FILE
$PYTHON "$CLAUDE_SKILLS_DIR/save-learnings/save-learnings.py" --help
```

## How it works

1. **Interactive mode** — prompts for a title, markdown content, optional category, and tags
2. **Batch mode** — reads a JSON array from stdin, saves multiple learnings at once
3. **List mode** — shows all saved learnings by category with previews
4. **Update mode** — revises an existing learning and records a `modified` timestamp

## Batch Save (non-interactive)

```bash
echo '[
  {"title":"Topic","content":"What I learned","category":"aws","tags":["tag1"]}
]' | $PYTHON "$CLAUDE_SKILLS_DIR/save-learnings/save-learnings.py" --json
```

## List with Filters

```bash
$PYTHON "$CLAUDE_SKILLS_DIR/save-learnings/save-learnings.py" --list --category aws
$PYTHON "$CLAUDE_SKILLS_DIR/save-learnings/save-learnings.py" --list --since 2026-05-01
```

## Storage

All learnings saved to `$OBSIDIAN_PATH/ai-learnings/` organized by category:

```
ai-learnings/
├── aws/
│   └── 2026-05-24-bedrock-inference.md
├── ai/
│   └── 2026-05-22-rag-architecture.md
└── 2026-05-20-general-learning.md
```

Each learning is a timestamped markdown file with YAML frontmatter:

```yaml
---
title: My Learning
date: 2026-05-24
time: 15:30:45
category: aws
tags: ["bedrock", "inference"]
modified: 2026-05-24  # only if updated
---
```

## Integration

After saving, query learnings with the `pageindex` skill (e.g. `/pageindex "What did I learn about Bedrock?"`).
