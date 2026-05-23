# social-transcribe PRD

Status: built

## Summary

social-transcribe is a local-first CLI that downloads and transcribes TikTok, Instagram, or YouTube videos — with automatic speaker diarization when multiple speakers are detected. Built for content creators, researchers, and developers who need fast, offline transcripts from social video.

## Problem

Social video platforms don't provide raw transcript files. Manual transcription is slow and error-prone. Existing transcription tools require manual audio file preparation and don't integrate download + transcript + diarization in one flow.

## Users

- Content creators reviewing their own videos
- Researchers/archiving social media content
- Developers building transcript pipelines
- Anyone needing offline access to spoken content

## MVP

- CLI command: `social-transcribe <url>` — download audio, transcribe, diarize, output
- Supports: YouTube, TikTok, Instagram (Reels, Videos)
- Transcription: Whisper (open-source, local)
- Speaker diarization: pyannote.audio — detects N speakers and labels segments
- Output: Markdown transcript with timestamps and speaker labels, optional JSON
- Fallback: if only 1 speaker detected, skip diarization labels

## Non-goals

- Real-time streaming transcription
- Video editing
- Cloud API dependency — everything runs locally after install

## Quality Target

- Accurate transcript for 5+ minute videos with multiple speakers
- Speaker labels (Speaker 1, Speaker 2...) applied correctly to segments
- Clean markdown output suitable for copy/paste
