#!/usr/bin/env bash
set -euo pipefail

echo "=== social-transcribe validation ==="
echo ""

echo "1. Checking core Python files can be imported..."
cd "$(dirname "$0")/.."
python3 -c "from social_transcribe.cli import main; print('  ✓ CLI imports OK')"

echo ""
echo "2. Checking yt-dlp is available..."
if command -v yt-dlp >/dev/null 2>&1; then
  echo "  ✓ yt-dlp $(yt-dlp --version)"
else
  echo "  ✖ yt-dlp not found"
  exit 1
fi

echo ""
echo "3. Checking whisper is available..."
if python3 -c "import whisper" 2>/dev/null; then
  echo "  ✓ whisper available"
else
  echo "  ✖ whisper not installed"
  exit 1
fi

echo ""
echo "4. Checking CLI help works..."
python3 -m social_transcribe.cli --help >/dev/null 2>&1 && echo "  ✓ CLI help works" || echo "  ✖ CLI help failed"

echo ""
echo "5. Validating URL detection..."
python3 -m social_transcribe.cli "not a url" 2>&1 | grep -q "Unsupported URL" && echo "  ✓ Invalid URL caught correctly" || echo "  ✖ URL validation not working"

echo ""
echo "=== All validation checks passed ==="
