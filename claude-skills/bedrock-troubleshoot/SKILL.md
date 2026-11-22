---
name: bedrock-troubleshoot
description: Diagnose and fix AWS Bedrock issues for Claude/Anthropic and Mantle/OpenAI-compatible paths. Use when encountering Bedrock errors, model access issues, authentication failures, or needing to verify Bedrock configuration.
---

# Bedrock Troubleshoot — AWS Bedrock Diagnostics

Automated diagnostics for AWS Bedrock covering both Claude (boto3) and Mantle (OpenAI-compatible) paths.

## Prerequisites

```bash
source ~/.venv/bin/activate
python3 -c "import boto3"
```

If missing: `uv pip install boto3`

## Usage

```bash
$PYTHON "$CLAUDE_SKILLS_DIR/bedrock-troubleshoot/diagnose.py"              # Interactive
$PYTHON "$CLAUDE_SKILLS_DIR/bedrock-troubleshoot/diagnose.py" --claude     # Claude path only
$PYTHON "$CLAUDE_SKILLS_DIR/bedrock-troubleshoot/diagnose.py" --mantle     # Mantle path only
$PYTHON "$CLAUDE_SKILLS_DIR/bedrock-troubleshoot/diagnose.py" --help       # Show help
```

## What It Checks

- AWS credentials configured correctly
- Bedrock access in correct region
- Available models (Claude or Qwen/OSS)
- Common configuration errors with specific fixes

## Two Paths

### Claude (boto3)
- Model ID: `us.anthropic.claude-sonnet-4-6`
- Region: `us-east-1`
- API version: `bedrock-2023-05-31` <!-- gitleaks:allow -->
- IAM permissions: `bedrock:InvokeModel`

### Mantle (OpenAI-compatible)
- Region: `us-west-2`
- Qwen/OSS model availability
- Bearer token generation
- OpenAI SDK compatibility

## Common Issues

| Error | Fix |
|-------|-----|
| `ValidationException: Could not validate input` | Model ID format wrong; use `us.anthropic.claude-sonnet-4-6` |
| `AccessDeniedException: not authorized` | IAM permissions missing `bedrock:InvokeModel` |
| `Unknown service: bedrock-runtime` | API version wrong; must be `bedrock-2023-05-31` |
| `401 Unauthorized` (Mantle) | Bearer token expired; regenerate with `aws-bedrock-token-generator` |
| `Region not supported` (Mantle) | Try us-west-2; not all regions have Mantle |
| `ValueError: Cannot specify both api_key and AWS credentials` (Claude SDK / `AnthropicBedrock`) | See **AWS_BEARER_TOKEN_BEDROCK conflicts with SigV4 creds** below |
| `403 ... "Authentication failed: Please make sure your API Key is valid"` even though `aws sts get-caller-identity` works | Same cause — see below |

## AWS_BEARER_TOKEN_BEDROCK conflicts with SigV4 creds

If `AWS_BEARER_TOKEN_BEDROCK` is set in your shell environment (Bedrock's newer
API-key auth mode), it silently takes priority in some clients and causes hard
failures in others — it does **not** gracefully fall back to IAM/SigV4:

- The `anthropic` SDK's `AnthropicBedrock` client reads `AWS_BEARER_TOKEN_BEDROCK`
  from the environment unconditionally as its default `api_key`, *before* looking
  at any `aws_profile`/`aws_access_key` you pass in. If the token is present
  **and** SigV4 credentials are also configured/passed, the SDK raises
  `ValueError: Cannot specify both api_key and AWS credentials` rather than
  picking one.
- If the token itself is stale/invalid and nothing else is passed, you instead
  get a `403` whose message ("Please make sure your API Key is valid") looks
  like an IAM problem but isn't — `aws sts get-caller-identity` will succeed
  fine because that's a completely different credential path.

**Diagnose**: `echo "${AWS_BEARER_TOKEN_BEDROCK:+set}"` — if that prints `set`,
the env var is present and is the likely culprit whenever a Bedrock call fails
despite valid AWS credentials.

**Fix**, in order of preference:
1. If you don't need the bearer-token/API-key auth path, unset it for the
   session: `unset AWS_BEARER_TOKEN_BEDROCK` (or remove it from `~/.zshrc`/
   `~/.zshenv` if it's set globally there).
2. In code that should always use IAM/SigV4 (e.g. a long-running app, not an
   interactive shell), explicitly clear it before constructing the client:
   `os.environ.pop("AWS_BEARER_TOKEN_BEDROCK", None)` — passing `aws_profile`
   alone is **not** sufficient, since the SDK reads the env var first and
   raises on the conflict rather than letting your explicit arg win.
3. If you specifically want to use the bearer-token/API-key path instead,
   don't pass any of `aws_profile`/`aws_access_key`/`aws_secret_key`/
   `aws_session_token` — those are what trigger the conflict check.

This bit an AI-coding-assistant session that had `AWS_BEARER_TOKEN_BEDROCK`
set from unrelated prior work while also having valid IAM creds configured —
the model ID looked wrong at first (400 on a bad ID after clearing the var),
but the *actual* blocker until then was this env var conflict producing a
403 that read like an auth/IAM issue.

## Reference Docs

Query via `pageindex` skill:
- `ai-learnings/aws/Bedrock-Implementation-Guide.md`
- `ai-learnings/aws/Claude-Bedrock-Inference-Profile-Format.md`
