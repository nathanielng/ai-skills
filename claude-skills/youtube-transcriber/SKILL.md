---
name: youtube-transcriber
description: Extract transcripts, titles, and author names from YouTube videos. Use when asked to get a transcript, captions, video metadata, summarize a YouTube video's spoken content, or fetch what was said in a video.
---

# YouTube Transcriber

Extract transcripts from YouTube videos using `youtube-transcript-api`. No API key required. Works with auto-generated and manual captions.

**Do not write new Python for this.** Run the script below. It fetches the transcript, builds the markdown header and saves the file.

## Prerequisites

- `youtube-transcript-api` installed (`uv pip install youtube-transcript-api`)
- `$YOUTUBE_TRANSCRIPTIONS_DIR` set (e.g. in `~/.zshrc`). The script exits with an error if it is not.
- Optional: `$AI_SHELL_SRC` (defaults to `~/code/ai-shell/src`)

## Usage

```bash
$PYTHON "$CLAUDE_SKILLS_DIR/youtube-transcriber/youtube-transcriber.py" "<youtube_url_or_video_id>"
```

Accepts any of:
- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://www.youtube.com/embed/VIDEO_ID`
- `https://youtube.com/v/VIDEO_ID`
- Just the video ID

## Output

The script saves to:

```
$YOUTUBE_TRANSCRIPTIONS_DIR/{VIDEO_ID}-{title_slug}-claude-transcript.md
```

printing the markdown to stdout and `✓ Saved to: <path>` to stderr. The file looks like:

```markdown
# {Video Title}

- **URL:** https://www.youtube.com/watch?v={VIDEO_ID}
- **Video ID:** {VIDEO_ID}

## Transcript

{transcript text}
```

The `outline`, `transcript-outline-html` and `sermon-outline*` skills rely on this exact filename and format, so don't rename or reformat the file.

## Metadata only

For title, author, duration etc. without saving a transcript, call the ai-shell extractor directly:

```bash
python3 ~/code/ai-shell/src/extractors/youtube_transcriber.py <video_id> --title   # also --author, --duration, --upload-date, --views
```

## Workflow

1. Run the script with the provided URL or video ID
2. Present the transcript text to the user and report the saved path (from the `✓ Saved to:` line)
3. If no transcript is available (disabled captions, private video), report the script's error to the user

## Python API

For other languages or custom use, import from `$AI_SHELL_SRC` (default `~/code/ai-shell/src`):

```python
from extractors.youtube_transcriber import get_transcript, get_title, slugify, extract_video_id

video_id = extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
transcript = get_transcript(video_id, languages=['en', 'es'])
title_slug = slugify(get_title(video_id))  # safe for filenames
```

## Limitations

- Only works on videos with captions enabled (auto-generated or manual)
- English captions only via this script (use the Python API for other languages)
- Private or age-restricted videos may not be accessible
