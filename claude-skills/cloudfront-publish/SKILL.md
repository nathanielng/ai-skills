---
name: cloudfront-publish
description: Publish a local file (e.g. a generated HTML page) to S3 and invalidate its CloudFront cache. Use when asked to publish, deploy, upload or put a page or file on the website.
---

# CloudFront Publish

Upload a local file to S3 and invalidate the CloudFront cache, using the script below. **Do not call the AWS CLI by hand.** The script discovers the bucket from the distribution, sets the content type, refuses to overwrite by accident and prints the public URL.

## Configuration

Settings live in `config.json` next to `publish.py` (installed at `~/.kiro/skills/cloudfront-publish/` or `~/.claude/skills/cloudfront-publish/`). Copy `config.example.json` to `config.json` and fill it in. The file is never stored in the repo, and `install-skills.sh` never overwrites or deletes it.

```json
{
  "distribution_id": "<CloudFront distribution ID>",
  "domain": "<public hostname, optional>",
  "bucket": "<S3 bucket, optional>",
  "key_prefix": "<prefix/, optional>"
}
```

| Key | Env override | Meaning |
|---|---|---|
| `distribution_id` | `CLOUDFRONT_DISTRIBUTION_ID` | Distribution to publish to. Required if the account has more than one. |
| `domain` | `CLOUDFRONT_DOMAIN` | Public hostname in the printed URL (default: the distribution's first alias). |
| `bucket` | `S3_BUCKET` | Bucket (default: derived from the distribution's origin). |
| `key_prefix` | `S3_KEY_PREFIX` | Prepended to the filename when no `s3-key` is given (default: none). |

Environment variables override `config.json`. If `distribution_id` is missing and there are several distributions, the script lists them and exits.

## Usage

```bash
$PYTHON "$CLAUDE_SKILLS_DIR/cloudfront-publish/publish.py" <local-file> [s3-key] [--dry-run] [--force]
```

- `local-file`: the file to publish (required)
- `s3-key`: destination path in the bucket (optional; defaults to `key_prefix` + filename)
- `--dry-run`: show the bucket, key and URL without changing anything
- `--force`: overwrite an existing object (without it the script exits with an error if the key exists)

## Workflow

1. Confirm the destination key with the user before publishing: the site is public and the key may overwrite an existing page. Check existing keys with `aws s3 ls s3://<bucket>/<prefix>/` if you need to match a naming convention.
2. Run with `--dry-run` first if the key is new or unclear.
3. Publish, then report the printed `Published:` URL and invalidation ID.
4. Optionally verify with `curl -s -o /dev/null -w '%{http_code}' <url>`.

## Requirements

- AWS CLI configured with permission for `cloudfront:ListDistributions`, `cloudfront:CreateInvalidation`, `s3:PutObject` and `s3:GetObject`/`s3:ListBucket` (for the overwrite check, via `head-object`)
- Python 3 standard library only
