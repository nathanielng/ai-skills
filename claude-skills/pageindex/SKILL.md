---
name: pageindex
description: Query your Obsidian vault using PageIndex (vectorless, reasoning-based RAG) with Claude via AWS Bedrock. Use when asked to search notes, find information in the vault, recall learnings, or answer questions from personal knowledge base.
---

# PageIndex — Obsidian Vault RAG

Query your Obsidian vault using PageIndex (vectorless, reasoning-based RAG) with Claude via AWS Bedrock.

## Prerequisites

```bash
source ~/.venv/bin/activate
python3 -c "import boto3, sentence_transformers, faiss"
```

If missing: `uv pip install boto3 sentence-transformers faiss-cpu`

## Usage

```bash
source ~/.venv/bin/activate
export OBSIDIAN_PATH="$HOME/Library/Mobile Documents/iCloud~md~obsidian/Documents/ObsidianVault"
$PYTHON "$CLAUDE_SKILLS_DIR/pageindex/obsidian-pageindex.py" "QUESTION"
$PYTHON "$CLAUDE_SKILLS_DIR/pageindex/obsidian-pageindex.py"   # Interactive mode
```

## How it works

1. **Semantic search** across indexed chunks from your Obsidian vault
2. **PageIndex** vectorless retrieval (reasoning-based, not similarity-based)
3. **Claude Sonnet 4.6** via AWS Bedrock generates answers from context
4. **Fallback mode** if Bedrock fails (shows context for manual reasoning)

## Configuration

- **Script**: `obsidian-pageindex.py`, in this skill's directory
- **Vault path**: Set via `OBSIDIAN_PATH` environment variable
- **Vector store**: `$OBSIDIAN_PATH/rag-vectorstore`
- **Bedrock**:
  - IAM user: `vault-bedrock` (configured in AWS credentials)
  - Region: `us-east-1` (global endpoint)
  - Model ID: `us.anthropic.claude-sonnet-4-6` (inference profile)
  - API version: `bedrock-2023-05-31` <!-- gitleaks:allow -->

## Examples

```bash
$PYTHON "$CLAUDE_SKILLS_DIR/pageindex/obsidian-pageindex.py" "What are my main work projects?"
$PYTHON "$CLAUDE_SKILLS_DIR/pageindex/obsidian-pageindex.py" "What did I learn about Bedrock?"
```

## Based on

[PageIndex](https://github.com/VectifyAI/PageIndex) — Vectorless, Reasoning-based RAG by VectifyAI
