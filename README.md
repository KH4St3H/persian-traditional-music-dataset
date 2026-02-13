# Persian Dastgah Detection Dataset

A tool for building structured audio datasets from YouTube videos for Persian dastgah classification and machine learning.

## Overview

This project provides tools to:
- Download audio from YouTube videos
- Trim audio clips to specific time ranges
- Organize datasets by monophonic/polyphonic texture, dastgah, and type
- Track metadata for machine learning workflows
- Cache downloads for efficient reuse

## Project Structure

```
dastgah-detection/
├── build_dataset.py          # Main dataset builder
├── urls.txt                   # Input file with video entries
├── youtube-downloader/        # YouTube download utilities
│   ├── youtube_audio_trimmer.py
│   └── requirements.txt
├── dataset/                   # Generated dataset
│   ├── monophonic/
│   │   └── {dastgah}/
│   │       └── {type}/
│   │           ├── {hash}.mp3
│   │           └── metadata.json
│   └── polyphonic/
│       └── {dastgah}/
│           └── {type}/
└── downloads/
    └── cache/                 # Cached full downloads
```

## Installation

### 1. Install Python Dependencies

```bash
pip install -r youtube-downloader/requirements.txt
```

Or manually:

```bash
pip install yt-dlp
```

**Optional (recommended for reliability):**

```bash
pip install bgutil-ytdlp-pot-provider
```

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

### Input File Format

Create a text file (e.g., `urls.txt`) with entries in this format:

```
instruments - dastgah - type - url - start - end
```

**Example:**

```
# Persian Dastgah Dataset
# Format: instruments - dastgah - type - url - start - end

setar - mahoor - avaz - https://www.youtube.com/watch?v=abc123 - 0:10 - 1:49
setar - mahoor - daramad - https://www.youtube.com/watch?v=abc123 - 0:12 - 0:51
setar,santoor - shur - pishdaramad - https://www.youtube.com/watch?v=xyz789 - 1:15 - 2:30
voice - shur - avaz - https://www.youtube.com/watch?v=def456 - 0:30 - 2:00
```

**Field Descriptions:**
1. **instruments**: Comma-separated list of instruments (e.g., `setar`, `setar,santoor`, `voice,tar`)
2. **dastgah**: Name of the dastgah (e.g., `mahoor`, `shur`, `segah`)
3. **type**: Type of piece (e.g., `avaz`, `daramad`, `pishdaramad`)
4. **url**: Full YouTube video URL
5. **start**: Start time (`MM:SS` or `HH:MM:SS`)
6. **end**: End time (`MM:SS` or `HH:MM:SS`)

## Dataset Structure

The generated dataset follows this hierarchy:

```
dataset/
├── mahoor/
│   ├── avaz/
│   │   ├── a3f2e1b9c4d5.mp3
│   │   └── metadata.json
│   ├── daramad/
│   │   ├── 7c8d9e0f1a2b.mp3
│   │   └── metadata.json
│   └── pishdaramad/
├── shur/
│   ├── avaz/
│   └── daramad/
└── segah/
```

### Filename Convention

Audio files are named using a 12-character hash of the YouTube URL:
- Example: `a3f2e1b9c4d5.mp3`
- Instrument information is stored in metadata.json
- This prevents duplicate downloads
- Same video used multiple times = reused from cache

### Metadata Files

**Per-Directory Metadata** (`metadata.json`):

```json
{
  "dastgah": "mahoor",
  "type": "avaz",
  "samples": [
    {
      "filename": "a3f2e1b9c4d5.mp3",
      "url": "https://www.youtube.com/watch?v=...",
      "instruments": ["setar"],
      "start_time": "0:10",
      "end_time": "1:49",
      "duration_seconds": 99.0,
      "url_hash": "a3f2e1b9c4d5",
      "download_date": "2026-02-13T15:30:45",
      "video_title": "ردیف میرزاعبدالله - ماهور"
    },
    {
      "filename": "7c8d9e0f1a2b.mp3",
      "url": "https://www.youtube.com/watch?v=...",
      "instruments": ["setar", "santoor"],
      "start_time": "0:00",
      "end_time": "2:30",
      "duration_seconds": 150.0,
      "url_hash": "7c8d9e0f1a2b",
      "download_date": "2026-02-13T16:30:45",
      "video_title": "اجرای گروهی - ماهور"
    }
  ]
}
```
## Example Workflow

```bash
# 1. Create input file
cat > my_dataset.txt << 'EOF'
setar - mahoor - avaz - https://www.youtube.com/watch?v=abc123 - 0:10 - 1:49
setar - mahoor - daramad - https://www.youtube.com/watch?v=abc123 - 2:00 - 3:30
EOF

# 2. Preview the plan
python build_dataset.py my_dataset.txt --dry-run

# 3. Build the dataset
python build_dataset.py my_dataset.txt

# 4. Verify the output
tree dataset/
cat dataset/mahoor/avaz/metadata.json

# 5. Add more entries and rebuild
echo "setar,santoor - shur - pishdaramad - https://... - 0:30 - 2:00" >> my_dataset.txt
python build_dataset.py my_dataset.txt  # Skips existing, adds new
```

## Contributing

Check out [CONTRIBUTING.md](CONTRIBUTING.md)

## License

This project is for educational and research purposes in Persian music analysis.