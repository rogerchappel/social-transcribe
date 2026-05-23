# social-transcribe

Download and transcribe social video (YouTube, TikTok, Instagram) with speaker diarization. 🎙️

## Problem

Social video platforms don't provide raw transcripts. Manual transcription is slow. Existing tools require manual file preparation. social-transcribe does it all in one command.

## Installation

```bash
pip install social-transcribe
```

Or from source:

```bash
git clone https://github.com/rogerchappel/social-transcribe.git
cd social-transcribe
pip install -e .
```

**Requirements:**
- `yt-dlp` (for video download)
- OpenAI Whisper (for transcription)
- `pyannote.audio` (for speaker diarization, optional)

## Quick Start

```bash
# Transcribe a YouTube video
social-transcribe "https://www.youtube.com/watch?v=example"

# Transcribe with speaker labels
social-transcribe "https://www.youtube.com/watch?v=example" --whisper-model small

# Save to markdown file
social-transcribe "https://www.youtube.com/watch?v=example" -o output.md

# JSON output for pipelines
social-transcribe "https://www.youtube.com/watch?v=example" -f json

# Transcribe an Instagram reel
social-transcribe "https://www.instagram.com/reel/ABC123/"

# Transcribe a TikTok
social-transcribe "https://www.tiktok.com/@user/video/123456"

# Skip diarization for speed
social-transcribe "https://www.youtube.com/watch?v=example" --no-diarize
```

## How It Works

1. **Download** — uses yt-dlp to extract audio from the video URL
2. **Transcribe** — runs Whisper locally to get word-level timestamps
3. **Diarize** — runs pyannote.audio to detect and label multiple speakers
4. **Output** — merges into clean markdown with speaker labels and timestamps

## Output

```markdown
# Transcript

**Source:** https://www.youtube.com/watch?v=example
**Language:** en
**Speakers detected:** 2

---

**Speaker 1** [00:00]
Welcome to today's video where we'll be discussing...

**Speaker 2** [00:15]
That's a great point, and I think...

**Speaker 1** [00:30]
Exactly, and that leads us to...
```

## Whisper Models

| Model    | Speed    | Accuracy |
| --------- | -------- | -------- |
| tiny      | Fastest  | Lowest   |
| base      | Fast     | Good     |
| small     | Medium   | Better   |
| medium    | Slow     | Great    |
| large     | Slowest  | Best     |

Default: `base`. For multi-speaker content, `small` or `medium` recommended.

## Speaker Diarization

Speaker diarization requires a Hugging Face token for the pyannote.audio pretrained model. Set it with:

```bash
export HUGGING_FACE_TOKEN=hf_your_token_here
```

Get a free token at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) and accept the pyannote/speaker-diarization model card.

Without the token, the tool still transcribes without speaker labels.

## CLI Reference

```
usage: social-transcribe [-h] [--output OUTPUT] [--format {markdown,json}]
                         [--language LANGUAGE]
                         [--whisper-model {tiny,base,small,medium,large}]
                         [--no-diarize] [--keep-audio]
                         url

Download and transcribe TikTok, Instagram, or YouTube videos with speaker diarization

positional arguments:
  url                   Video URL (YouTube, TikTok, Instagram)

options:
  -h, --help            show this help message and exit
  --output OUTPUT, -o OUTPUT
                        Output file path (default: stdout)
  --format {markdown,json}, -f {markdown,json}
                        Output format (default: markdown)
  --language LANGUAGE, -l LANGUAGE
                        Language code for Whisper
  --whisper-model {tiny,base,small,medium,large}, -m
                        Whisper model size (default: base)
  --no-diarize          Skip speaker diarization
  --keep-audio          Keep downloaded audio file
```


## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup and PR guidelines.

## License

MIT.
