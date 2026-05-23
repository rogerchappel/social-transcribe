import sys
import subprocess
import json
import argparse

def main():
    parser = argparse.ArgumentParser(prog="social-transcribe", description="Download and transcribe TikTok, Instagram, or YouTube videos with speaker diarization")
    parser.add_argument("url", help="Video URL (YouTube, TikTok, Instagram)")
    parser.add_argument("--output", "-o", default=None, help="Output file path (default: stdout)")
    parser.add_argument("--format", "-f", choices=["markdown", "json"], default="markdown", help="Output format")
    parser.add_argument("--language", "-l", default=None, help="Language code for Whisper (default: auto-detect)")
    parser.add_argument("--whisper-model", "-m", default="base", choices=["tiny", "base", "small", "medium", "large"], help="Whisper model size")
    parser.add_argument("--no-diarize", action="store_true", help="Skip speaker diarization")
    parser.add_argument("--keep-audio", action="store_true", help="Keep downloaded audio file after transcription")

    args = parser.parse_args()

    # Validate URL
    supported_domains = ["youtube.com", "youtu.be", "tiktok.com", "instagram.com"]
    if not any(domain in args.url.lower() for domain in supported_domains):
        print(f"Error: Unsupported URL. Supported platforms: YouTube, TikTok, Instagram", file=sys.stderr)
        sys.exit(1)

    try:
        from .pipeline import transcribe_video
        result = transcribe_video(
            url=args.url,
            whisper_model=args.whisper_model,
            language=args.language,
            diarize=not args.no_diarize,
            keep_audio=args.keep_audio,
        )

        if args.format == "markdown":
            from .pipeline import format_markdown
            output_text = format_markdown(result)
        else:
            output_text = json.dumps(result, indent=2, ensure_ascii=False)

        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output_text)
            print(f"Transcript written to {args.output}")
        else:
            print(output_text)

    except ImportError as e:
        print(f"Error: Required package not installed: {e}", file=sys.stderr)
        print("Install with: pip install social-transcribe", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
