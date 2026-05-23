# social-transcribe v0.1.0 Release Notes

## What's New

social-transcribe is a local-first CLI that downloads and transcribes videos from
YouTube, TikTok, and Instagram with optional speaker diarization.

## Verified Features

- ✅ Audio extraction via yt-dlp from YouTube, TikTok, Instagram
- ✅ Whisper transcription with multiple model sizes (tiny → large)
- ✅ Speaker diarization ready (requires Hugging Face token)
- ✅ Markdown and JSON output formats
- ✅ Branch protection applied

## Known Limitations

- pyannote.audio speaker diarization requires `pip install pyannote.audio` and
  a Hugging Face access token with the pyannote/speaker-diarization model
  agreement
- Single-speaker videos automatically skip the diarization step

## Test Results

Real-world test: Instagram reel with 22 lines of transcribed content extracted
from a 49-second video. Full pipeline verified: yt-dlp → whisper → output.

