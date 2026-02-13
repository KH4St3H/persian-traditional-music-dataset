# YouTube Audio Downloader and Trimmer

A simple Python program to download audio from YouTube videos and trim them to specific time ranges.

## Installation

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install yt-dlp
```

**Optional (for enhanced reliability):**

If you encounter download issues, install the PO token provider plugin:

```bash
pip install bgutil-ytdlp-pot-provider
```

This automatically handles YouTube's authentication challenges.

### 2. Install ffmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH.

## Usage

### Command Line

**Download audio only:**
```bash
python youtube_audio_trimmer.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

**Download and trim audio:**
```bash
python youtube_audio_trimmer.py "https://www.youtube.com/watch?v=VIDEO_ID" 0:30 2:15
```

**Download and trim with custom output:**
```bash
python youtube_audio_trimmer.py "https://www.youtube.com/watch?v=VIDEO_ID" 1:00 3:30 output.mp3
```

### As a Python Module

```python
from youtube_audio_trimmer import download_audio, trim_audio

# Download audio
audio_file = download_audio("https://www.youtube.com/watch?v=VIDEO_ID")

# Trim audio (times can be "MM:SS", "HH:MM:SS", or seconds as int/float)
trimmed_file = trim_audio(audio_file, "0:30", "2:15")

# Or with seconds
trimmed_file = trim_audio(audio_file, 30, 135)  # 30 seconds to 2:15
```

## Time Format

Times can be specified in multiple formats:
- **MM:SS** - Minutes and seconds (e.g., `1:30` = 1 minute 30 seconds)
- **HH:MM:SS** - Hours, minutes, and seconds (e.g., `1:15:30` = 1 hour 15 minutes 30 seconds)
- **Seconds** - Integer or float when using as a module (e.g., `90` = 1 minute 30 seconds)

## Examples

```bash
# Download full audio
python youtube_audio_trimmer.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Download and trim from 30 seconds to 1 minute 45 seconds
python youtube_audio_trimmer.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" 0:30 1:45

# Download and trim from 1:15 to 3:30
python youtube_audio_trimmer.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" 1:15 3:30

# Download and trim with custom output filename
python youtube_audio_trimmer.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" 0:00 1:00 my_audio.mp3
```

## Output

- Downloaded files are saved in the `downloads/` directory
- Trimmed files are saved with a descriptive name including the time range
- Audio format: MP3 at 192kbps

## Features

- ✓ Download audio from YouTube in high quality
- ✓ Automatic conversion to MP3
- ✓ Trim audio to specific time ranges using ffmpeg
- ✓ Flexible time format support
- ✓ Can be used as command-line tool or Python module
- ✓ Descriptive filenames for trimmed audio
- ✓ Compatible with Python 3.13+ (no pydub/pyaudioop dependency issues)

## Technical Details

- Uses `yt-dlp` for downloading YouTube audio
- Uses `ffmpeg` directly for audio trimming (no Python audio libraries needed)
- Works on all platforms: macOS, Linux, Windows
- Compatible with all Python 3.x versions
