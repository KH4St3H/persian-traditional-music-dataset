#!/usr/bin/env python3
"""
YouTube Audio Downloader and Trimmer
Downloads audio from YouTube videos and trims them to specified time ranges.
"""

import os
import sys
import subprocess
from pathlib import Path

try:
    import yt_dlp
except ImportError as e:
    print(f"Error: Missing required library - {e}")
    print("\nPlease install required packages:")
    print("  pip install yt-dlp")
    print("\nNote: You also need ffmpeg installed on your system:")
    print("  macOS: brew install ffmpeg")
    print("  Linux: sudo apt install ffmpeg")
    print("  Windows: Download from https://ffmpeg.org/download.html")
    sys.exit(1)


def check_ffmpeg():
    """Check if ffmpeg is installed."""
    try:
        subprocess.run(['ffmpeg', '-version'],
                      stdout=subprocess.PIPE,
                      stderr=subprocess.PIPE,
                      check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Error: ffmpeg is not installed or not in PATH")
        print("\nPlease install ffmpeg:")
        print("  macOS: brew install ffmpeg")
        print("  Linux: sudo apt install ffmpeg")
        print("  Windows: Download from https://ffmpeg.org/download.html")
        return False


def download_audio(youtube_url, output_path="downloads"):
    """
    Download audio from YouTube video.

    Args:
        youtube_url: YouTube video URL
        output_path: Directory to save the downloaded audio

    Returns:
        Path to the downloaded audio file
    """
    # Create output directory if it doesn't exist
    Path(output_path).mkdir(parents=True, exist_ok=True)

    # Configure yt-dlp options
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
        'noplaylist': True,  # Only download single video, not playlists
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': False,
        'no_warnings': False,
    }

    print(f"Downloading audio from: {youtube_url}")

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(youtube_url, download=True)
            filename = ydl.prepare_filename(info)
            # Replace extension with .mp3
            audio_file = os.path.splitext(filename)[0] + '.mp3'

        print(f"✓ Downloaded: {audio_file}")
        return audio_file

    except Exception as e:
        print(f"Error downloading audio: {e}")
        return None


def trim_audio(input_file, start_time, end_time, output_file=None):
    """
    Trim audio file to specified time range using ffmpeg.

    Args:
        input_file: Path to input audio file
        start_time: Start time in format "MM:SS" or "HH:MM:SS" or seconds (int/float)
        end_time: End time in format "MM:SS" or "HH:MM:SS" or seconds (int/float)
        output_file: Path for output file (optional, auto-generated if not provided)

    Returns:
        Path to the trimmed audio file
    """
    print(f"\nTrimming audio: {input_file}")
    print(f"From {start_time} to {end_time}")

    try:
        # Convert start time to string format for ffmpeg
        start_str = format_time_for_ffmpeg(start_time)

        # Calculate duration
        start_seconds = parse_time_to_seconds(start_time)
        end_seconds = parse_time_to_seconds(end_time)
        duration = end_seconds - start_seconds

        # Generate output filename if not provided
        if output_file is None:
            base_name = os.path.splitext(input_file)[0]
            time_range = f"{str(start_time).replace(':', '-')}_to_{str(end_time).replace(':', '-')}"
            output_file = f"{base_name}_trimmed_{time_range}.mp3"

        # Use ffmpeg to trim the audio
        cmd = [
            'ffmpeg',
            '-i', input_file,
            '-ss', start_str,
            '-t', str(duration),
            '-acodec', 'libmp3lame',
            '-b:a', '192k',
            '-y',  # Overwrite output file if it exists
            output_file
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            print(f"FFmpeg error: {result.stderr}")
            return None

        print(f"✓ Saved trimmed audio: {output_file}")
        return output_file

    except Exception as e:
        print(f"Error trimming audio: {e}")
        return None


def parse_time_to_seconds(time_str):
    """
    Convert time string to seconds.

    Args:
        time_str: Time in format "MM:SS" or "HH:MM:SS" or seconds (int/float)

    Returns:
        Time in seconds
    """
    if isinstance(time_str, (int, float)):
        return float(time_str)

    parts = str(time_str).split(':')

    if len(parts) == 2:  # MM:SS
        minutes, seconds = map(float, parts)
        return minutes * 60 + seconds

    elif len(parts) == 3:  # HH:MM:SS
        hours, minutes, seconds = map(float, parts)
        return hours * 3600 + minutes * 60 + seconds

    else:
        raise ValueError(f"Invalid time format: {time_str}. Use MM:SS or HH:MM:SS")


def format_time_for_ffmpeg(time_str):
    """
    Convert time to ffmpeg-compatible format (HH:MM:SS).

    Args:
        time_str: Time in format "MM:SS" or "HH:MM:SS" or seconds (int/float)

    Returns:
        Time string in HH:MM:SS format
    """
    total_seconds = parse_time_to_seconds(time_str)

    hours = int(total_seconds // 3600)
    minutes = int((total_seconds % 3600) // 60)
    seconds = total_seconds % 60

    return f"{hours:02d}:{minutes:02d}:{seconds:06.3f}"


def main():
    """Main function with example usage."""
    print("=" * 60)
    print("YouTube Audio Downloader and Trimmer")
    print("=" * 60)

    # Check if ffmpeg is installed
    if not check_ffmpeg():
        sys.exit(1)

    # Example usage
    if len(sys.argv) < 2:
        print("\nUsage:")
        print("  python youtube_audio_trimmer.py <youtube_url> [start_time] [end_time]")
        print("\nExample:")
        print("  python youtube_audio_trimmer.py 'https://www.youtube.com/watch?v=dQw4w9WgXcQ' 0:30 1:45")
        print("\nOr use it as a module:")
        print("  from youtube_audio_trimmer import download_audio, trim_audio")
        print("\nTime format: MM:SS or HH:MM:SS")
        return

    youtube_url = sys.argv[1]

    # Download audio
    audio_file = download_audio(youtube_url)

    if audio_file is None:
        print("Failed to download audio.")
        return

    # Trim audio if times are provided
    if len(sys.argv) >= 4:
        start_time = sys.argv[2]
        end_time = sys.argv[3]

        output_file = None
        if len(sys.argv) >= 5:
            output_file = sys.argv[4]

        trimmed_file = trim_audio(audio_file, start_time, end_time, output_file)

        if trimmed_file:
            print(f"\n✓ Success! Trimmed audio saved to: {trimmed_file}")
    else:
        print(f"\n✓ Success! Audio saved to: {audio_file}")
        print("To trim, provide start and end times as additional arguments.")


if __name__ == "__main__":
    main()
