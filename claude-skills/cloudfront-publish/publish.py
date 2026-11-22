#!/usr/bin/env python3
"""
Publish a local file to S3 + CloudFront.

Usage:
    python publish.py <local-file> [s3-key] [--dry-run] [--force]

    local-file  Path to the file to upload.
    s3-key      S3 key (path within the bucket). Defaults to S3_KEY_PREFIX + filename.
    --dry-run   Show what would be uploaded and invalidated, change nothing.
    --force     Overwrite an existing object (otherwise the script refuses).

Configuration lives in config.json next to this script (copy
config.example.json). Nothing account-specific is stored in the repo; the
installer never overwrites or deletes config.json. Each setting can be
overridden by an environment variable of the same purpose:

    config.json key   env override              meaning
    distribution_id   CLOUDFRONT_DISTRIBUTION_ID  Distribution to publish to.
                                                  Required if the account has
                                                  more than one distribution.
    domain            CLOUDFRONT_DOMAIN           Public hostname to print in the
                                                  URL (default: the distribution's
                                                  first alias, else cloudfront.net).
    bucket            S3_BUCKET                   Bucket (default: derived from the
                                                  distribution's first origin).
    key_prefix        S3_KEY_PREFIX               Prepended to the filename when no
                                                  s3-key is given (default: none).
"""

import json
import mimetypes
import os
import subprocess
import sys
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent / "config.json"
ENV_OVERRIDES = {
    "distribution_id": "CLOUDFRONT_DISTRIBUTION_ID",
    "domain": "CLOUDFRONT_DOMAIN",
    "bucket": "S3_BUCKET",
    "key_prefix": "S3_KEY_PREFIX",
}

CONTENT_TYPE_MAP = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css",
    ".js": "application/javascript",
    ".json": "application/json",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".svg": "image/svg+xml",
    ".pdf": "application/pdf",
}


def load_config():
    """config.json (if present) with environment-variable overrides applied."""
    config = {}
    if CONFIG_PATH.exists():
        try:
            config = json.loads(CONFIG_PATH.read_text())
        except json.JSONDecodeError as e:
            print(f"ERROR: {CONFIG_PATH} is not valid JSON: {e}", file=sys.stderr)
            sys.exit(1)
    for key, env in ENV_OVERRIDES.items():
        if os.environ.get(env):
            config[key] = os.environ[env]
    return config


def run(cmd, parse_json=True, check=True):
    result = subprocess.run(cmd, capture_output=True, text=True)
    if check and result.returncode != 0:
        print(f"ERROR: {' '.join(cmd)}\n{result.stderr.strip()}", file=sys.stderr)
        sys.exit(1)
    if not parse_json:
        return result
    return json.loads(result.stdout) if result.stdout.strip() else {}


def list_distributions():
    data = run(["aws", "cloudfront", "list-distributions"])
    return data.get("DistributionList", {}).get("Items", []) or []


def pick_distribution(distros, wanted):
    if not distros:
        print("No CloudFront distributions found.", file=sys.stderr)
        sys.exit(1)
    if wanted:
        for d in distros:
            if d["Id"] == wanted:
                return d
        print(f"distribution_id {wanted} (config.json / CLOUDFRONT_DISTRIBUTION_ID) not found in this account.", file=sys.stderr)
        sys.exit(1)
    if len(distros) == 1:
        return distros[0]
    print(f"Multiple distributions found; set distribution_id in {CONFIG_PATH} to one of:", file=sys.stderr)
    for d in distros:
        aliases = ",".join((d.get("Aliases") or {}).get("Items") or []) or d["DomainName"]
        print(f"  {d['Id']}  {aliases}", file=sys.stderr)
    sys.exit(1)


def bucket_from_origin(origin_domain):
    # "<bucket>.s3.amazonaws.com" or "<bucket>.s3.<region>.amazonaws.com"
    return origin_domain.split(".s3.")[0]


def public_host(distro, config):
    if config.get("domain"):
        return config["domain"]
    aliases = (distro.get("Aliases") or {}).get("Items") or []
    return aliases[0] if aliases else distro["DomainName"]


def content_type_for(path):
    ct = CONTENT_TYPE_MAP.get(path.suffix.lower())
    if ct:
        return ct
    guessed, _ = mimetypes.guess_type(str(path))
    return guessed or "application/octet-stream"


def object_exists(bucket, key):
    r = run(["aws", "s3api", "head-object", "--bucket", bucket, "--key", key], parse_json=False, check=False)
    return r.returncode == 0


def main():
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args or "--help" in flags:
        print(__doc__)
        sys.exit(0 if "--help" in flags else 1)
    dry, force = "--dry-run" in flags, "--force" in flags

    local = Path(args[0]).expanduser().resolve()
    if not local.exists():
        print(f"File not found: {local}", file=sys.stderr)
        sys.exit(1)

    config = load_config()
    distro = pick_distribution(list_distributions(), config.get("distribution_id"))
    dist_id = distro["Id"]
    bucket = config.get("bucket") or bucket_from_origin(distro["Origins"]["Items"][0]["DomainName"])
    key = args[1].lstrip("/") if len(args) > 1 else config.get("key_prefix", "") + local.name
    ct = content_type_for(local)
    host = public_host(distro, config)

    print(f"Distribution  {dist_id}")
    print(f"Bucket        {bucket}")
    print(f"Upload        {local.name}  ->  s3://{bucket}/{key}  ({ct})")
    exists = object_exists(bucket, key)
    if exists and not force:
        print(f"ERROR: s3://{bucket}/{key} already exists. Re-run with --force to overwrite.", file=sys.stderr)
        sys.exit(2)
    if exists:
        print("(overwriting existing object)")

    if dry:
        print(f"[dry-run] would invalidate /{key}\n[dry-run] would publish https://{host}/{key}")
        return

    run(["aws", "s3", "cp", str(local), f"s3://{bucket}/{key}", "--content-type", ct], parse_json=False)
    data = run(["aws", "cloudfront", "create-invalidation", "--distribution-id", dist_id, "--paths", f"/{key}"])
    inv = data.get("Invalidation", {})
    print(f"\nPublished:    https://{host}/{key}")
    print(f"Invalidation: {inv.get('Id', '?')}  ({inv.get('Status', '?')})")


if __name__ == "__main__":
    main()
