---
name: bedrock-models
description: List available Amazon Bedrock foundation models and cross-region/global inference profiles. Use when the user asks what models are available in Bedrock, wants to check if a specific model exists, needs model IDs for configuration, asks about cross-region or global inference profiles, hits AccessDeniedException or model-not-found errors on newer models, wants to use the latest Claude models (Opus 5.6, Sonnet 5.6, Haiku 5.5, and earlier) or OpenAI GPT-6.3 Astra/GPT-6.1 Sol/GPT-6 Astra/GPT-5.6 on Bedrock, wants to use GLM 5.3 (Z.AI) or Kimi K3 (Moonshot AI), or asks about quota burndown, prompt caching, in-region inference in Seoul/Singapore, or SCP Region restrictions for CRIS.
---

# Bedrock Foundation Models & Inference Profiles

List available Amazon Bedrock foundation models and cross-region/global inference profiles.

## When to use

- User asks what models are available in Bedrock
- User wants to check if a specific model exists
- User needs model IDs for configuration
- User asks about cross-region or global inference profiles
- User gets `AccessDeniedException` or model-not-found errors on newer models
- User wants to use the latest Claude models (Opus 5.6, Sonnet 5.6, Haiku 5.5, and earlier)
- User wants to use OpenAI GPT-6.3 Astra, GPT-6.1 Sol, GPT-6 Astra or GPT-5.6 (Sol, Terra, Luna) on Bedrock
- User wants to use GLM 5.3 (Z.AI) or Kimi K3 (Moonshot AI) on Bedrock
- User asks about quota burndown, prompt caching, or SCP Region restrictions for CRIS
- User asks about in-region inference for Claude in Seoul or Singapore

## Important: newer models may require inference profiles

Some newer Bedrock models (recent Claude generations, and OpenAI GPT-5.6 / GPT-6.1 Sol) are **only
available via inference profiles**, not via in-region `foundation-model` ARNs. If you
try to invoke a new model using a plain model ID like
`anthropic.claude-sonnet-4-5-20250929-v1:0` and get an `AccessDeniedException` or
`ResourceNotFoundException`, try the global profile ID instead:
`global.anthropic.claude-sonnet-4-5-20250929-v1:0`. OpenAI GPT-5.6 and GPT-6.1 Sol
have no plain in-Region model ID on `bedrock-runtime` — they are inference-profile-only.
Claude Opus 5 and Sonnet 5 are the same: no in-Region model ID exists on `bedrock-runtime`
for either, even for a single-Region call, except in the Regions listed below. GLM 5.3 and
Kimi K3 are also CRIS-only.

**Rule of thumb:**
- Opus 5.6 / Sonnet 5.6 / GPT-6.3 Astra → always an inference profile on `bedrock-runtime`
- Older models (Claude 3 Haiku, Claude 3 Sonnet, Titan, etc.) → use plain model ID
- Models released in 2025 and later, and all OpenAI GPT-5.6/6.1 variants → check for a
  global or geo inference profile first
- Opus 5 / Sonnet 5 specifically → use an inference profile on `bedrock-runtime`, except for
  in-Region inference with the direct model ID in Seoul (`ap-northeast-2`, both models),
  Singapore (`ap-southeast-1`, Sonnet 5 only) and London (`eu-west-2`, Sonnet 5 only)
- GLM 5.3 / Kimi K3 → CRIS-only, no in-Region model ID at all
- When in doubt → run `list-inference-profiles` (see below) to find the correct ID

**Separately from ID format: an `AccessDeniedException` / 403 "not available for this
account" (as opposed to a 404 not-found) can be an access problem that no ID variant will
fix.** In commercial Regions there is no per-model access request: third-party models are
subscribed automatically on first invocation, which needs `aws-marketplace:Subscribe` and
`ViewSubscriptions` permissions and a valid payment method (the Bedrock console's **Model
access** page applies to GovCloud only). Anthropic models earlier than Claude Opus 4.7 also
need the one-time use case form on `bedrock-runtime`. Some models need extra account-level
access from AWS Sales. See
[Request access to models](https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html).
Claude Opus 5.6 also needs the `aws_review` data retention mode (see its section).

## Which section to read

Current models with full sections: **Claude Opus 5.6, Sonnet 5.6, Haiku 5.5** and **OpenAI
GPT-6.3 Astra** (facts checked 2026-12-29). For other models, see the
[model cards index](https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards.html)
rather than inferring IDs, Regions or APIs from a sibling model.

---

## Foundation Models

```bash
aws bedrock list-foundation-models --region <region> --query 'modelSummaries[].{id:modelId,name:modelName,provider:providerName,input:inputModalities,output:outputModalities,streaming:responseStreamingSupported}' --output table
```

### Filter by provider

```bash
aws bedrock list-foundation-models --region <region> --by-provider anthropic --output table
```

### Filter by modality

```bash
aws bedrock list-foundation-models --region <region> --by-input-modality TEXT --output table
aws bedrock list-foundation-models --region <region> --by-output-modality IMAGE --output table
```

### Available filters

- `--by-provider`: anthropic, meta, amazon, cohere, mistral, ai21, stability
- `--by-input-modality`: TEXT, IMAGE, EMBEDDING
- `--by-output-modality`: TEXT, IMAGE, EMBEDDING
- `--by-customization-type`: FINE_TUNING, CONTINUED_PRE_TRAINING

---

## Inference Profiles (cross-region and global)

Inference profiles are the correct way to invoke newer models. There are two types:

| Type | Profile ID prefix | Routes to | Best for |
|---|---|---|---|
| **Geographic** | `us.`, `eu.`, `apac.`, `au.`, `ca.`, `jp.`, `in.`, `us-gov.` (varies by model) | Within that geography | Data residency requirements |
| **Global** | `global.` | Any supported commercial region worldwide | Cost savings (~10%), newer models |

### List all inference profiles

```bash
aws bedrock list-inference-profiles --region <region> --query 'inferenceProfileSummaries[].{id:inferenceProfileId,name:inferenceProfileName,type:type,status:status}' --output table
```

### Filter by type (SYSTEM_DEFINED = AWS-managed profiles)

```bash
aws bedrock list-inference-profiles --region <region> --type-equals SYSTEM_DEFINED --query 'inferenceProfileSummaries[].{id:inferenceProfileId,name:inferenceProfileName,status:status}' --output table
```

### Filter by geo prefix

```bash
# Global profiles (route worldwide)
aws bedrock list-inference-profiles --region <region> --query 'inferenceProfileSummaries[?starts_with(inferenceProfileId,`global.`)].{id:inferenceProfileId,name:inferenceProfileName}' --output table

# US cross-region
aws bedrock list-inference-profiles --region <region> --query 'inferenceProfileSummaries[?starts_with(inferenceProfileId,`us.`)].{id:inferenceProfileId,name:inferenceProfileName}' --output table

# EU cross-region
aws bedrock list-inference-profiles --region <region> --query 'inferenceProfileSummaries[?starts_with(inferenceProfileId,`eu.`)].{id:inferenceProfileId,name:inferenceProfileName}' --output table

# APAC cross-region
aws bedrock list-inference-profiles --region <region> --query 'inferenceProfileSummaries[?starts_with(inferenceProfileId,`apac.`)].{id:inferenceProfileId,name:inferenceProfileName}' --output table
```

### Using a global profile ID in API calls

Pass the global profile ID as the `modelId` — no other change to your API call:

```python
response = bedrock_runtime.invoke_model(
    modelId="global.anthropic.claude-sonnet-4-5-20250929-v1:0",  # global profile ID
    body=json.dumps({...}),
    contentType="application/json",
    accept="application/json",
)
```

---

## Claude Opus 5.6 / Sonnet 5.6

Both: 1M context, 128K max output, text + image in, text out. `bedrock-runtime` only, with
the **Messages, Converse and Invoke** APIs (no Responses / Chat Completions, no
`bedrock-mantle`). Inference profile required: there is no in-Region ID in any Region.

| | Opus 5.6 | Sonnet 5.6 |
|---|---|---|
| Model ID (for IAM ARNs) | `anthropic.claude-opus-5-6` | `anthropic.claude-sonnet-5-6` |
| Global profile | `global.anthropic.claude-opus-5-6` | `global.anthropic.claude-sonnet-5-6` |
| Geo profiles | `us.` | `us.`, `in.` |
| Data retention | **must opt in** to `aws_review` (below) | no opt-in listed |
| Fallback-credit targets | Opus 5.5, Opus 5, Opus 4.8 | Sonnet 5.5, Sonnet 5 |

There is no `eu.` or `au.` profile: workloads that must stay in the EU or Australia cannot
use these two models. Source Regions outside the geo profiles use `global.`; GovCloud is
listed for Geo inference, so check `list-inference-profiles` there for the ID.

**Opus 5.6 data retention.** Invocation requires account retention mode `aws_review`
(or an approved zero-data-retention arrangement). This lets AWS retain inputs and outputs
for up to 30 days, with possible human review, so get the account owner's agreement before
changing it. The setting is per Region, and `bedrock-runtime` and `bedrock-mantle` keep
separate settings.

```bash
aws bedrock get-account-data-retention --region us-east-1
aws bedrock put-account-data-retention --mode aws_review --region us-east-1
```

**Behaviour that breaks code written for older Claude models:**
- Adaptive thinking is always on; `"thinking": {"type": "disabled"}` is not accepted.
  Control depth with effort: `low`, `medium` (default), `high`, `xhigh`, `max`.
- Sampling: leave `temperature` and `top_p` unset (or 1.0 / 0.99). `top_k` is rejected.
- `tool_choice` supports only `auto` and `none`, so you cannot force a tool call.
- Replay earlier turns (including thinking blocks) unchanged, or the request returns 400.
  Thinking blocks are bound to the model and AWS account that produced them.
- No implicit prompt caching. Explicit caching: 512-token minimum, 4 checkpoints,
  5 minute or 1 hour TTL.
- Standard tier only (no Priority or Flex). Batch inference is supported. Output burndown 10x.
- Compaction beta values: `compact-2026-09-04`, `compact-2026-01-12`.

```python
from anthropic import Anthropic
from aws_bedrock_token_generator import provide_token

client = Anthropic(
    base_url="https://bedrock-runtime.us-east-1.amazonaws.com/anthropic",
    api_key=provide_token(region="us-east-1"),
)
response = client.messages.create(
    model="global.anthropic.claude-sonnet-5-6",  # or global.anthropic.claude-opus-5-6
    max_tokens=16000,
    output_config={"effort": "high"},
    messages=[{"role": "user", "content": "..."}],
)
print(next(b.text for b in response.content if b.type == "text"))
```

```python
# Converse: effort goes in additionalModelRequestFields
import boto3
client = boto3.client("bedrock-runtime", region_name="us-east-1")
response = client.converse(
    modelId="global.anthropic.claude-opus-5-6",
    messages=[{"role": "user", "content": [{"text": "..."}]}],
    additionalModelRequestFields={"output_config": {"effort": "high"}},
)
```

---

## Claude Haiku 5.5

The fast, low-cost Claude model: 1M context, 128K max output, text + image in, text out.

- **IDs:** `global.anthropic.claude-haiku-5-5`, or geo `us.`, `ca.`, `eu.`, `au.`, `jp.`,
  `in.`. AWS marks one or more of its profiles as "limited model selection": read
  [that page](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-limited-model-selection.html)
  before depending on a geo profile.
- **In-Region on `bedrock-runtime`:** `anthropic.claude-haiku-5-5` in `eu-west-2` (London) only.
- **APIs:** Messages, Converse, Invoke on `bedrock-runtime`; Messages only on
  `bedrock-mantle`, where the model card lists only `us-gov-west-1`.
- **Thinking:** adaptive, on by default, and *can* be turned off (effort is then capped at
  `high`). Effort levels `low` to `max`, default `medium`.
- **Caching:** explicit only, 512-token minimum, 4 checkpoints, 5 minute or 1 hour TTL.
- **Pricing is tiered:** prompts over 100,000 tokens are billed at higher long-context rates.
- **No batch inference.** Standard tier only. Output burndown 10x.

Call it like Sonnet 5.6 above with `model="global.anthropic.claude-haiku-5-5"`.

---

## OpenAI GPT-6.3 Astra

1,050,000-token context, 130,000 max output, text + image in (audio and video "coming
soon"), text out.

- **`bedrock-runtime`:** `us.openai.gpt-6.3-astra` or `global.openai.gpt-6.3-astra` (no
  in-Region ID). Responses, Chat Completions, Converse, Invoke. No Messages API.
- **`bedrock-mantle`:** `openai.gpt-6.3-astra` in `us-east-1` only, Responses and Chat
  Completions on the `/openai/v1` path (not `/v1`).
- **Runtime limits:** no server-side tool use (mantle has it); Guardrails with Converse
  only; application inference profiles with InvokeModel and Converse only; explicit prompt
  caching not available with Converse. Web search and structured outputs are supported.
- **Converse** rejects `document` blocks and images inside `toolResult`; send documents
  through the Responses API as `input_file`.
- Standard tier only (no Priority, Flex or Ultrafast listed). Output burndown 10x.

| Standard, per 1M tokens | Input | Cache write (30 min) | Cache read | Output |
|---|---|---|---|---|
| Global CRIS, up to 272K input | $8.00 | $10.00 | $0.40 | $40.00 |
| US CRIS / mantle, up to 272K input | $8.80 | $11.00 | $0.44 | $44.00 |
| Global CRIS, over 272K input | $16.00 | $20.00 | $0.80 | $60.00 |
| US CRIS / mantle, over 272K input | $17.60 | $22.00 | $0.88 | $66.00 |

```python
from aws_bedrock_token_generator import provide_token
from openai import OpenAI

region = "us-east-1"
client = OpenAI(
    base_url=f"https://bedrock-runtime.{region}.amazonaws.com/openai/v1",
    api_key=provide_token(region=region),
)
response = client.responses.create(
    model="global.openai.gpt-6.3-astra",
    input="...",
    max_output_tokens=4000,
)
print(response.output_text)
```

---

## OpenAI GPT-5.6 on Bedrock (Sol, Terra, Luna)

Three general-purpose GPT-5.6 variants — **Sol**, **Terra**, **Luna** — are available on
Bedrock in 25+ Regions via cross-Region inference (CRIS) only; there is no plain
in-Region model ID for GPT-5.6. All three accept text + image input, return text, have
a 1M-token context window, support reasoning mode, server-side tool calling, and prompt
caching. Callable via the OpenAI Responses API, OpenAI Chat Completions API, or the
Bedrock Converse API, on the `bedrock-runtime` endpoint.

Profile IDs follow the same `us.` / `global.` pattern as Claude (there are also `in.`
profiles for India Regions and `us-gov.` profiles for GovCloud):

| Profile | Example ID | Routes to |
|---|---|---|
| US geographic | `us.openai.gpt-5.6-terra` | us-east-1, us-east-2, us-west-2 (+ us-west-1, ca-central-1, ca-west-1 as source Regions) |
| Global | `global.openai.gpt-5.6-terra` | Any supported commercial Region worldwide (US, Canada, Europe, Asia Pacific, Middle East, South America) |

Swap `-terra` for `-sol` or `-luna` for the other two variants. See the [Bedrock
cross-Region inference support page](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-support.html)
for the authoritative, current source→destination Region list — it changes as AWS adds
Regions.

### Calling GPT-5.6 — OpenAI SDK pointed at the Bedrock endpoint

```python
from aws_bedrock_token_generator import provide_token
from openai import OpenAI

region = "us-east-1"
client = OpenAI(
    base_url=f"https://bedrock-runtime.{region}.amazonaws.com/openai/v1",
    api_key=provide_token(region=region),  # short-term Bedrock API key from AWS creds, ~12h
)

response = client.responses.create(
    model="global.openai.gpt-5.6-terra",
    input="Summarize the difference between horizontal and vertical scaling in two sentences.",
    max_output_tokens=512,
)
print(response.output_text)
```

Chat Completions works the same way with the same client:

```python
response = client.chat.completions.create(
    model="global.openai.gpt-5.6-terra",   # or "us.openai.gpt-5.6-terra" for geo
    messages=[{"role": "user", "content": "In one sentence, what is cross-Region inference in Amazon Bedrock?"}],
    max_completion_tokens=2000,
    reasoning_effort="low",
)
```

### Calling GPT-5.6 — Bedrock Converse API (no OpenAI SDK dependency)

```python
import boto3
client = boto3.client("bedrock-runtime", region_name="us-east-1")
response = client.converse(
    modelId="global.openai.gpt-5.6-terra",
    messages=[{"role": "user", "content": [{"text": "List three common uses for a message queue."}]}],
    inferenceConfig={"maxTokens": 512},
)
print(response["output"]["message"]["content"][0]["text"])
```

Use `converse_stream` with identical arguments for streaming.

### bedrock-runtime vs bedrock-mantle — and why "Region availability" means three different things

`bedrock-runtime` is available in every Region where Bedrock itself is offered — it is
never the constraint. `bedrock-mantle` is available in a **fixed 13-Region set plus two
GovCloud Regions**, and on top of that, **which of those Regions a given model actually
supports on mantle varies per model** — verified against the model cards, not assumed:

| Model | `bedrock-mantle` Regions | Notes |
|---|---|---|
| GPT-5.6 (Sol/Terra/Luna) | `us-east-1`, `us-east-2`, `us-west-2`, `us-gov-west-1`, `us-gov-east-1` | 5 Regions — a subset of mantle's general footprint, US-only (+GovCloud), **no CRIS on mantle at all** for this model |
| GPT-6 Astra | `us-east-1`, `us-west-2` (`us-west-2` is Standard tier only) | No geo/global routing on mantle for this model either |
| GPT-6.1 Sol | `us-east-1` only | In-region only on mantle; no Geo or Global CRIS on mantle. `bedrock-runtime` covers US CRIS + Global CRIS |
| Claude Opus 5 / Sonnet 5 | `us-east-1`, `us-gov-west-1`, `eu-north-1`, `eu-west-1`, `ap-southeast-4` | 5 Regions, but a *different* 5 than GPT-5.6's — spans US, EU and APAC, not US-only. **No Geo or Global CRIS on mantle** for these either — the model card lists `N/A`/`N/A` |
| mantle endpoint generally | `us-east-1`, `us-east-2`, `us-west-2`, `ap-south-1`, `ap-northeast-1`, `ap-southeast-2`, `ap-southeast-3`, `eu-central-1`, `eu-west-1`, `eu-west-2`, `eu-south-1`, `eu-north-1`, `sa-east-1`, `us-gov-west-1`, `us-gov-east-1` | the endpoint's own ceiling — models are always a subset of this, never wider |

So don't reason from "mantle supports 13+ Regions" to "this model is available on
mantle in 13+ Regions" — check the specific model card
(`docs.aws.amazon.com/bedrock/latest/userguide/model-card-<provider>-<model>.html`)
every time, and don't assume two models share a mantle Region list just because
they're both "5 Regions" — GPT-5.6's set and Claude Opus/Sonnet 5's set overlap only
on `us-east-1` and `us-gov-west-1`. `bedrock-runtime` is where the earlier "25+
Regions via CRIS" framing for GPT-5.6 applies — that count is `bedrock-runtime`'s CRIS
reach, not mantle's.

Use `bedrock-runtime` for new applications — it has Responses, Chat Completions,
Converse, and Anthropic Messages APIs, and is where Guardrails, intelligent prompt
routing, and CRIS live. `bedrock-mantle` is a second endpoint with server-side tool use
(incl. web search) and Projects/Workspaces; keep using it only if an existing workload
has an in-Region requirement that mantle satisfies **in a Region mantle actually
supports for that model**.

---

## Claude Opus 5 / Sonnet 5 — no in-Region ID, a third geo prefix, no CRIS on mantle

Verified against both model cards — Opus 5 and Sonnet 5 share the identical shape,
just with `claude-opus-5` swapped for `claude-sonnet-5` throughout:

- **No in-Region model ID exists on `bedrock-runtime` at all** — the Programmatic
  Access table lists the in-Region endpoint URL as `N/A`. You must use an inference
  profile (geo or global) even for a single-Region call. This differs from Claude
  3/3.5/4 generations, where a plain `anthropic.claude-...` ID still works in-Region.
- **Exception: some Regions support in-Region inference** — `ap-northeast-2` (Seoul)
  supports Opus 5 + Sonnet 5 in-Region; `ap-southeast-1` (Singapore) and `eu-west-2`
  (London) support Sonnet 5 only. Use the direct model ID
  `anthropic.claude-opus-5` or `anthropic.claude-sonnet-5` from those Regions. No
  inference profile needed — requests stay within that Region.
- **Geo prefixes beyond `us.` and `eu.`** — `us.` (US + Canada) and `eu.` (EU) are joined
  by `au.` (Australia) and `in.` (India), for both Opus 5 and Sonnet 5. Check whether a
  model supports them before assuming only `us.`/`eu.` exist.
- **`bedrock-mantle` supports the model, but with no CRIS at all** — the Programmatic
  Access table lists `N/A` for both the Geo and Global inference ID columns on
  `bedrock-mantle`, and the model card confirms it: only 5 Regions
  (`us-east-1`, `us-gov-west-1`, `eu-north-1`, `eu-west-1`, `ap-southeast-4`) support
  the model on mantle at all, and every call there is in-Region only. If your workload
  is mantle-only and needs cross-Region routing for Opus 5/Sonnet 5, there is no path
  — only `bedrock-runtime`'s geo/global profiles route across Regions.
- **`bedrock-runtime` Region reach is broad** — 34+ Regions support the model on that
  endpoint via Geo and/or Global CRIS (or in-Region where listed above), spanning US,
  Canada, GovCloud, EU, APAC, Middle East, Africa, South America and Mexico. Check the
  model card for which of In-Region, Geo, or Global applies to a specific Region.
- **Compaction supported** — pass `"betas": ["compact-2026-09-04"]` in the Messages API
  to enable context compaction.
- **Adaptive thinking on by default** — the `thinking` field is optional; reasoning is
  active unless you explicitly pass `"thinking": {"type": "disabled"}`.

```python
# Messages API — profile ID as model, same shape as other Claude generations
from anthropic import Anthropic
from aws_bedrock_token_generator import provide_token

client = Anthropic(
    base_url="https://bedrock-runtime.us-east-1.amazonaws.com/anthropic",
    api_key=provide_token(region="us-east-1"),
)
response = client.messages.create(
    model="global.anthropic.claude-sonnet-5",     # or us./eu./au./in. for geo
    max_tokens=1024,
    messages=[{"role": "user", "content": "..."}],
)
```

```python
# In-Region from Seoul (no inference profile needed)
import boto3, json
client = boto3.client("bedrock-runtime", region_name="ap-northeast-2")
response = client.invoke_model(
    modelId="anthropic.claude-sonnet-5",   # direct model ID: Seoul, Singapore, London
    body=json.dumps({"anthropic_version": "bedrock-2023-05-31",
                     "max_tokens": 1024,
                     "messages": [{"role": "user", "content": "..."}]}),
    contentType="application/json", accept="application/json",
)
```

IAM: same 3-statement geo / 3-ARN global pattern as other `InvokeModel`-only Claude
models (see below) — Opus 5/Sonnet 5 use `bedrock:InvokeModel`/Converse, not the
OpenAI-style bearer-token auth, so the 4-statement GPT-5.6 shape does not apply here.

---

## GPT-6 Astra — a newer, larger model with a pricing quirk

GPT-6 Astra (launched Sep 8, 2026) is OpenAI's most capable model on Bedrock — distinct
from the GPT-5.6 family above, larger context (1.05M tokens, 128K max output), and also
**inference-profile-only on `bedrock-runtime`**: no in-Region model ID works there, same
shape as GPT-5.6. IDs: `us.openai.gpt-6-astra` (geo) / `global.openai.gpt-6-astra`
(global). Supports Responses, Chat Completions, Converse and Invoke on `bedrock-runtime`,
**not** the Messages API.

**Global CRIS is priced lower than In-Region or Geo CRIS**, which carry a 10% premium.
Standard short-context rates per 1M tokens: $10 input / $50 output (Global), $11 / $55
(Geo, In-Region). Check the model card for long-context and Ultrafast rates.

`bedrock-mantle` access for GPT-6 Astra is in `us-east-1` and `us-west-2`, in-Region only —
see the region table above.

Feature limits on `bedrock-runtime` worth knowing before you plan around them:
**Application inference profiles** work only with InvokeModel and Converse (not
Responses/Chat Completions), **explicit prompt caching** and **Guardrails** have API
restrictions, and **server-side tool use** is not supported (it is on mantle). Structured
outputs are supported. Output burndown rate is 10x.

Check the model card for the current model before assuming any of the above —
`docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-<model>.html`.

---

## GPT-6.1 Sol — bedrock-runtime CRIS + bedrock-mantle in-region

GPT-6.1 Sol (launched Sep 29, 2026) is available on both endpoints:
- **`bedrock-runtime`**: CRIS only — no in-Region model ID. Use `us.openai.gpt-6.1-sol`
  (US geo) or `global.openai.gpt-6.1-sol` (global). Supports Responses, Chat Completions,
  Converse, and Invoke APIs.
- **`bedrock-mantle`**: In-region in `us-east-1` only, using model ID `openai.gpt-6.1-sol`.
  Supports Responses and Chat Completions APIs (not Converse/Invoke on mantle).

Context window: 1M tokens. Max output: 131,072 tokens. Input: text + image. Output: text.
**No server-side tool use** on `bedrock-runtime`. Output burndown rate: 10x.

**Ultrafast tier** is supported (Standard + Ultrafast only; Priority/Flex not available).
Set `"service_tier": "ultrafast"` on the Responses API. Ultrafast costs 6× Standard.

**Pricing (Standard, per 1M tokens):**

| Inference option | Input | Output | Notes |
|---|---|---|---|
| Global CRIS (`bedrock-runtime`) | $2.00 | $10.00 | — |
| US CRIS (`bedrock-runtime`) | $2.20 | $11.00 | 10% premium vs Global |
| In-Region (`bedrock-mantle` us-east-1) | $2.20 | $11.00 | same as US CRIS |
| Long context (>272K input tokens) | 2× | 1.5× | applies to full request |

Cache write: 1.25× input rate. Cache read: 0.05× input rate (30 min TTL).

```python
from aws_bedrock_token_generator import provide_token
from openai import OpenAI

region = "us-east-1"
client = OpenAI(
    base_url=f"https://bedrock-runtime.{region}.amazonaws.com/openai/v1",
    api_key=provide_token(region=region),
)
response = client.responses.create(
    model="global.openai.gpt-6.1-sol",
    input="Explain cross-Region inference in Amazon Bedrock.",
    max_output_tokens=512,
)
print(response.output_text)
```

Ultrafast via `bedrock-mantle` (`us-east-1` only):
```python
client = OpenAI(base_url="https://bedrock-mantle.us-east-1.api.aws/openai/v1",
                api_key=provide_token(region="us-east-1"))
response = client.responses.create(model="openai.gpt-6.1-sol",
                                    service_tier="ultrafast",
                                    input="...", max_output_tokens=512)
```

---

## GLM 5.3 (Z.AI) — enterprise-only, CRIS-only, agentic coding

GLM 5.3 (launched Oct 5, 2026) is Z.AI's flagship model for complex software engineering
and agentic tasks. MoE architecture: 744B total parameters, ~40B active per token.
Context window: 1M tokens. Max output: 128K tokens. Input: text only. Output: text.

**Access is limited to eligible enterprise customers** — contact your AWS account team.

- **CRIS only**: `us.zai.glm-5.3` (US geo) or `global.zai.glm-5.3` (global). No
  in-Region model ID, no `bedrock-mantle` support.
- **APIs**: Responses, Chat Completions, Converse, Invoke on `bedrock-runtime`.
- **Bedrock features**: Guardrails, Model evaluation, Agents, Flows, Prompt management,
  Structured outputs, Implicit + Explicit prompt caching (1,024 token min, 30 min TTL).
  No Intelligent prompt routing, Knowledge base, or Abuse detection.
- **Pricing**: see Amazon Bedrock pricing page (not listed publicly in model card).
- **Selectable reasoning effort**: pass `"reasoning_effort": "max"` (or `"low"`) in the
  request body to trade latency/token cost against task performance.

```python
from aws_bedrock_token_generator import provide_token
from openai import OpenAI

region = "us-west-2"
client = OpenAI(
    api_key=provide_token(region=region),
    base_url=f"https://bedrock-runtime.{region}.amazonaws.com/openai/v1",
)
resp = client.responses.create(
    input="Refactor this function to be iterative: ...",
    model="global.zai.glm-5.3",
)
print(resp.output_text)
```

---

## Kimi K3 (Moonshot AI) — first open-weight with explicit caching

Kimi K3 (launched Sep 18, 2026) is Moonshot AI's most capable open-weight model.
2.8 trillion parameters. Context window: 1M tokens. Input: text + image. Output: text.

- **CRIS only**: `us.moonshotai.kimi-k3` (US geo), `in.moonshotai.kimi-k3` (India geo),
  or `global.moonshotai.kimi-k3` (global). No in-Region model ID, no `bedrock-mantle`.
- **APIs**: Responses, Chat Completions, Converse, Invoke on `bedrock-runtime`.
- **Recommend Chat Completions or Responses over Converse** — Converse has a known
  failure (`InternalServerException`) when reasoning content from prior turns is
  included in multi-turn requests (affects LangChain, Strands Agents by default).
  To use Converse for multi-turn, strip reasoning blocks from prior turns manually.
- **First open-weight on Bedrock with explicit prompt caching** — 1,024 token min,
  30 min TTL, Responses and Chat Completions APIs only.
- **Service tiers**: Standard, Priority (1.75× Standard), Flex (0.5× Standard).
  Reserved not supported.

**Pricing (Standard, per 1M tokens):**

| Inference option | Input | Output | Cache read | Cache write |
|---|---|---|---|---|
| Global CRIS | $3.00 | $15.00 | $0.30 | $3.75 |
| US CRIS | $3.30 | $16.50 | $0.33 | $4.125 |
| India CRIS | $3.30 | $16.50 | $0.33 | $4.125 |

```python
from aws_bedrock_token_generator import provide_token
from openai import OpenAI

region = "us-west-2"
client = OpenAI(
    api_key=provide_token(region=region),
    base_url=f"https://bedrock-runtime.{region}.amazonaws.com/openai/v1",
)
resp = client.responses.create(
    input="What is Byte-Pair Encoding in AI?",
    model="global.moonshotai.kimi-k3",
)
print(resp.output_text)
```

---

## IAM for cross-Region inference

### Geographic profile — 3 statements

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "GrantGeoCrisProfileAndProjectAccess",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel"],
      "Resource": [
        "arn:aws:bedrock:<SOURCE_REGION>:<ACCOUNT>:inference-profile/us.openai.gpt-5.6-terra",
        "arn:aws:bedrock:<SOURCE_REGION>:<ACCOUNT>:project/default"
      ]
    },
    {
      "Sid": "GrantGeoCrisDestinationModelAccess",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel"],
      "Resource": [
        "arn:aws:bedrock:us-east-1::foundation-model/openai.gpt-5.6-terra",
        "arn:aws:bedrock:us-east-2::foundation-model/openai.gpt-5.6-terra",
        "arn:aws:bedrock:us-west-2::foundation-model/openai.gpt-5.6-terra"
      ],
      "Condition": {
        "StringLike": {
          "bedrock:InferenceProfileArn": "arn:aws:bedrock:<SOURCE_REGION>:<ACCOUNT>:inference-profile/us.openai.gpt-5.6-terra"
        }
      }
    },
    {
      "Sid": "AllowBearerTokenAuth",
      "Effect": "Allow",
      "Action": ["bedrock:CallWithBearerToken"],
      "Resource": "*"
    }
  ]
}
```

### Global profile — 4 statements

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "GrantGlobalCrisProfileAndProjectAccess",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel"],
      "Resource": [
        "arn:aws:bedrock:<REQUESTING_REGION>:<ACCOUNT>:inference-profile/global.openai.gpt-5.6-terra",
        "arn:aws:bedrock:<REQUESTING_REGION>:<ACCOUNT>:project/default"
      ],
      "Condition": { "StringEquals": { "aws:RequestedRegion": "<REQUESTING_REGION>" } }
    },
    {
      "Sid": "GrantGlobalCrisInRegionModelAccess",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel"],
      "Resource": ["arn:aws:bedrock:<REQUESTING_REGION>::foundation-model/openai.gpt-5.6-terra"],
      "Condition": {
        "StringEquals": {
          "aws:RequestedRegion": "<REQUESTING_REGION>",
          "bedrock:InferenceProfileArn": "arn:aws:bedrock:<REQUESTING_REGION>:<ACCOUNT>:inference-profile/global.openai.gpt-5.6-terra"
        }
      }
    },
    {
      "Sid": "GrantGlobalCrisGlobalModelAccess",
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel"],
      "Resource": ["arn:aws:bedrock:::foundation-model/openai.gpt-5.6-terra"],
      "Condition": {
        "StringEquals": {
          "aws:RequestedRegion": "unspecified",
          "bedrock:InferenceProfileArn": "arn:aws:bedrock:<REQUESTING_REGION>:<ACCOUNT>:inference-profile/global.openai.gpt-5.6-terra"
        }
      }
    },
    {
      "Sid": "AllowBearerTokenAuth",
      "Effect": "Allow",
      "Action": ["bedrock:CallWithBearerToken"],
      "Resource": "*"
    }
  ]
}
```

Notes:
- `bedrock:CallWithBearerToken` + `project/default` access are needed because the
  OpenAI-compatible Responses/Chat Completions APIs authenticate via a Bedrock API key
  (bearer token), not just IAM SigV4.
- Add `bedrock:InvokeModelWithResponseStream` to the inference-profile and
  foundation-model statements if you use `ConverseStream`.
- Removing any one statement cleanly disables that capability for the role — a fast way
  to turn off CRIS for specific roles without deny statements, or use an explicit deny
  on `global.`/`us.` inference-profile ARNs instead.
- This shape (profile-scoped `project/default` access, `CallWithBearerToken`) is
  specific to models reachable via the OpenAI-compatible APIs (GPT-5.6). The
  three-statement Claude/generic pattern in the section below still applies to
  models that are only ever called via `InvokeModel`/Converse.

### SCP Region restrictions and CRIS

Global CRIS requests set `aws:RequestedRegion` to `unspecified`, not a Region name, so a
Region-restrictive SCP will block them unless you carve out an exemption. Prefer
exempting via the `bedrock:InferenceProfileArn` condition key (set automatically by
Bedrock) over widening your Region allowlist, since widening opens those Regions to
every service, not just Bedrock. Your **source** Region still needs to be in the
allowlist either way. Ready-made sample:
[Bedrock CRIS Region-control SCP](https://github.com/aws-samples/service-control-policy-examples/blob/main/Region-controls/Deny-access-to-AWS-based-on-the-requested-AWS-region-with-Bedrock-CRIS.json).

Keep only the geo prefixes your data residency rules allow.

```json
{
  "Sid": "DenyBedrockInferenceOutsideApprovedRegionsUnlessCris",
  "Effect": "Deny",
  "Action": ["bedrock:Invoke*"],
  "Resource": "*",
  "Condition": {
    "StringNotEquals": { "aws:RequestedRegion": ["<APPROVED_REGION_1>", "<APPROVED_REGION_2>"] },
    "ArnNotLike": {
      "bedrock:InferenceProfileArn": [
        "arn:aws:bedrock:*:*:inference-profile/us.*",
        "arn:aws:bedrock:*:*:inference-profile/eu.*",
        "arn:aws:bedrock:*:*:inference-profile/apac.*",
        "arn:aws:bedrock:*:*:inference-profile/au.*",
        "arn:aws:bedrock:*:*:inference-profile/in.*",
        "arn:aws:bedrock:*:*:inference-profile/ca.*",
        "arn:aws:bedrock:*:*:inference-profile/jp.*",
        "arn:aws:bedrock:*:*:inference-profile/global.*"
      ]
    }
  }
}
```

---

## Quota burndown and prompt caching (GPT-5.6, and generally applicable)

On-demand quotas are tokens-per-minute (TPM) **per inference profile** — a geo profile
and a global profile for the same model have separate quota pools, so switching between
them changes what you're drawing from.

Burndown formula per request:

```
Input tokens + Cache-write input tokens + (Output tokens × burndown rate)
```

For GPT-5.6, the output burndown rate is **10x** — one output token costs 10 tokens of
TPM quota. A 2,000-input/1,000-output request depletes 12,000 tokens of quota, not
3,000. Check current rates on the
[Bedrock quotas page](https://docs.aws.amazon.com/bedrock/latest/userguide/quotas-token-burndown.html)
since they vary by model. Cache **read** tokens don't count toward burndown at all —
this is what makes prompt caching a direct lever on quota, not just latency/cost.

Practices:
- Request quota increases before launch, not reactively after throttling in prod.
- Watch CloudWatch per-inference-profile quota utilization metrics; geo and global are
  separate series.
- Load test against the *actual* profile type (geo or global) you'll run in production
  — their quotas don't share a pool.

### Prompt caching

GPT-5.6 supports implicit caching (default; breakpoint auto-placed at the latest
message — good for growing conversations) and explicit caching (you mark the end of a
stable prefix — good for a fixed long system prompt + varying user turn). On
`bedrock-runtime`, explicit caching works with the **Responses API only**. Minimum
1,024 tokens per cache breakpoint. Pass `prompt_cache_key` so requests sharing a prefix
route to the same cache. Works with both geo and global profiles.

```python
response = client.responses.create(
    model=model_id,
    input=[
        {"role": "system", "content": [
            {"type": "input_text", "text": long_stable_prefix,
             "prompt_cache_breakpoint": {"mode": "explicit"}}
        ]},
        {"role": "user", "content": "the part that changes every request"},
    ],
    max_output_tokens=300,
    prompt_cache_key="my-prefix-v1",
)
# response.usage.input_tokens_details.cached_tokens
```

---

## IAM requirements for global inference profiles (Claude / generic InvokeModel-only models)

Global inference requires **three separate IAM statements** — one for each ARN pattern.
A single `bedrock:InvokeModel` on the foundation-model ARN alone will **not** work.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowGlobalInferenceProfile",
      "Effect": "Allow",
      "Action": "bedrock:InvokeModel",
      "Resource": "arn:aws:bedrock:<REGION>:<ACCOUNT>:inference-profile/global.<MODEL>"
    },
    {
      "Sid": "AllowRegionalFoundationModel",
      "Effect": "Allow",
      "Action": "bedrock:InvokeModel",
      "Resource": "arn:aws:bedrock:<REGION>::foundation-model/<MODEL>"
    },
    {
      "Sid": "AllowGlobalFoundationModel",
      "Effect": "Allow",
      "Action": "bedrock:InvokeModel",
      "Resource": "arn:aws:bedrock:::foundation-model/<MODEL>"
    }
  ]
}
```

Key points:
- Statement 1: inference-profile ARN includes account ID, has region, has `inference-profile/global.` path
- Statement 2: foundation-model ARN has region, **no** account ID (double `::`)
- Statement 3: global foundation-model ARN has **no** region and **no** account ID (triple `:::`) — this is intentional and required for cross-region routing

### CDK example (global inference profile)

```typescript
// Three resources required for global inference profiles
role.addToPolicy(new iam.PolicyStatement({
  sid: 'BedrockGlobalInference',
  actions: ['bedrock:InvokeModel'],
  resources: [
    // 1. Inference profile (account-scoped)
    `arn:aws:bedrock:${stack.region}:${stack.account}:inference-profile/global.anthropic.claude-sonnet-4-5-20250929-v1:0`,
    // 2. Regional FM
    `arn:aws:bedrock:${stack.region}::foundation-model/anthropic.claude-sonnet-4-5-20250929-v1:0`,
    // 3. Global FM (no region, no account)
    `arn:aws:bedrock:::foundation-model/anthropic.claude-sonnet-4-5-20250929-v1:0`,
  ],
}));
```

---

## Notes

- **SYSTEM_DEFINED** type = AWS-managed cross-region/global profiles
- **APPLICATION** type = user-created profiles
- `list-foundation-models` shows in-region models; it will **not** show global-only models
- `list-inference-profiles` is the source of truth for what's available to invoke
- CloudTrail logs cross-region requests in your source region; check `additionalEventData.inferenceRegion` to see where the request was actually processed
- Manual region enablement is NOT required for cross-region inference to function
- SCP note: if your org blocks unused regions, add `"aws:RequestedRegion": "unspecified"` to the allow list for global profiles to work

## Default region

Use `us-east-1` if the user doesn't specify a region.
