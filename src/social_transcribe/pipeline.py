import os
import tempfile
import subprocess
import json
import re
from typing import Optional
from pathlib import Path


def download_audio(url: str, output_path: str) -> str:
    """Download audio from a social video URL using yt-dlp.
    
    Returns the path to the downloaded audio file.
    """
    cmd = [
        "yt-dlp",
        "-x",  # Extract audio
        "--audio-format", "wav",
        "-o", output_path,
        "--no-playlist",
        "--quiet",
        url,
    ]
    
    print(f"Downloading audio from {url}...", flush=True)
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        raise Exception(f"yt-dlp failed: {result.stderr}")
    
    # Find the actual output file
    output_dir = os.path.dirname(output_path)
    wav_files = list(Path(output_dir).glob("*.wav"))
    if not wav_files:
        raise Exception(f"yt-dlp succeeded but no .wav file found in {output_dir}")
    return str(wav_files[-1])


def transcribe_with_whisper(audio_path: str, model_name: str = "base", language: Optional[str] = None) -> dict:
    """Transcribe audio using OpenAI Whisper.
    
    Returns dict with segments and text.
    """
    import whisper
    
    print(f"Loading Whisper model '{model_name}'...", flush=True)
    model = whisper.load_model(model_name)
    
    print(f"Transcribing {audio_path}...", flush=True)
    result = model.transcribe(
        audio_path,
        language=language,
        word_timestamps=True,
    )
    
    return result


def diarize_speakers(audio_path: str, audio: Optional[dict] = None) -> list:
    """Run speaker diarization using pyannote.audio.
    
    Returns list of dict with speaker_id, start, end for each segment.
    """
    from pyannote.audio import Pipeline
    import torch
    
    print("Loading diarization pipeline...", flush=True)
    
    # Try to load with Hugging Face token if available
    hf_token = os.environ.get("HUGGING_FACE_TOKEN")
    if hf_token:
        pipeline = Pipeline.from_pretrained(
            "pyannote/speaker-diarization-3.1",
            use_auth_token=hf_token,
        )
    else:
        # Use the open pretrained model
        pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization")
    
    if torch.cuda.is_available():
        pipeline.to(torch.device("cuda"))
    
    print(f"Running speaker diarization on {audio_path}...", flush=True)
    diarization = pipeline(audio_path)
    
    segments = []
    for turn, _, speaker in diarization.itertracks(yield_label=True):
        segments.append({
            "speaker": speaker,
            "start": turn.start,
            "end": turn.end,
        })
    
    # Determine number of unique speakers
    unique_speakers = set(s["speaker"] for s in segments)
    n_speakers = len(unique_speakers)
    print(f"Detected {n_speakers} speaker(s)", flush=True)
    
    return segments


def merge_transcript_with_diarization(transcript: dict, diarization: list) -> list:
    """Merge whisper transcript with speaker diarization.
    
    For each transcript segment, find which speaker was active and assign label.
    """
    merged_segments = []
    
    for seg in transcript.get("segments", []):
        seg_start = seg.get("start", 0)
        seg_end = seg.get("end", 0)
        seg_text = seg.get("text", "").strip()
        
        # Find the dominant speaker in this time window
        speaker_overlap = {}
        for spk_seg in diarization:
            # Calculate overlap between transcript segment and speaker segment
            overlap_start = max(seg_start, spk_seg["start"])
            overlap_end = min(seg_end, spk_seg["end"])
            if overlap_start < overlap_end:
                overlap_duration = overlap_end - overlap_start
                speaker = spk_seg["speaker"]
                speaker_overlap[speaker] = speaker_overlap.get(speaker, 0) + overlap_duration
        
        # Assign the speaker with most overlap
        if speaker_overlap:
            dominant_speaker = max(speaker_overlap, key=speaker_overlap.get)
            # Normalize to Speaker N format
            speaker_num = re.search(r'\d+', dominant_speaker)
            if speaker_num:
                speaker_label = f"Speaker {speaker_num.group()}"
            else:
                speaker_label = f"Speaker 1"
        else:
            speaker_label = "Speaker ?"
        
        merged_segments.append({
            "speaker": speaker_label,
            "start": seg_start,
            "end": seg_end,
            "text": seg_text,
            "words": seg.get("words", []),
        })
    
    return merged_segments


def count_speakers(diarization: list) -> int:
    """Count unique speakers in diarization output."""
    return len(set(s["speaker"] for s in diarization)) if diarization else 0


def transcribe_video(
    url: str,
    whisper_model: str = "base",
    language: Optional[str] = None,
    diarize: bool = True,
    keep_audio: bool = False,
) -> dict:
    """Full pipeline: download → transcribe → diarize → merge.
    
    Returns dict with metadata, segments, and full text.
    """
    temp_dir = tempfile.mkdtemp(prefix="social-transcribe-")
    try:
        # Step 1: Download audio
        audio_path = download_audio(url, os.path.join(temp_dir, "audio.wav"))
        
        # Step 2: Transcribe with Whisper
        transcript = transcribe_with_whisper(audio_path, whisper_model, language)
        
        # Step 3: Optional speaker diarization
        do_diarize = diarize
        diarization = []
        if do_diarize:
            try:
                diarization = diarize_speakers(audio_path)
                do_diarize = count_speakers(diarization) > 1
                if not do_diarize:
                    print("Only 1 speaker detected, skipping diarization labels", flush=True)
            except Exception as e:
                print(f"Diarization skipped ({e})", flush=True)
                do_diarize = False
        
        # Merge
        if do_diarize and diarization:
            segments = merge_transcript_with_diarization(transcript, diarization)
        else:
            segments = [
                {
                    " speaker": None,
                    "start": s.get("start", 0),
                    "end": s.get("end", 0),
                    "text": s.get("text", "").strip(),
                    "words": s.get("words", []),
                }
                for s in transcript.get("segments", [])
            ]
        
        # Build full text
        speaker_count = count_speakers(diarization) if diarization else 0
        
        result = {
            "url": url,
            "whisper_model": whisper_model,
            "language": transcript.get("language", "unknown"),
            "speakers_detected": speaker_count,
            "diarization_applied": do_diarize,
            "segments": segments,
        }
        
        return result
    
    finally:
        if not keep_audio:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)


def format_markdown(result: dict) -> str:
    """Format transcript as readable markdown with speaker labels."""
    lines = []
    lines.append(f"# Transcript")
    lines.append(f"\n**Source:** {result['url']}")
    lines.append(f"\n**Language:** {result.get('language', 'unknown')}")
    lines.append(f"\n**Speakers detected:** {result.get('speakers_detected', 0)}")
    lines.append(f"\n---\n")
    
    for seg in result.get("segments", []):
        speaker = seg.get("speaker")
        start = seg.get("start", 0)
        text = seg.get("text", "").strip()
        if not text:
            continue
        
        # Format timestamp
        mins = int(start // 60)
        secs = int(start % 60)
        timestamp = f"[{mins:02d}:{secs:02d}]"
        
        if speaker:
            lines.append(f"**{speaker}** {timestamp}")
        else:
            lines.append(f"{timestamp}")
        
        lines.append(text)
        lines.append("")
    
    return "\n".join(lines)
