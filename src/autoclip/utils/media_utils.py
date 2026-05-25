"""
AutoClip AI - Media Utilities
Common video, audio, and image processing utilities used across agents.
"""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Optional, Union, Literal
from loguru import logger


def get_video_info(video_path: str) -> dict:
    """Extract comprehensive video metadata using ffprobe."""
    try:
        cmd = [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            video_path,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            return {"error": result.stderr}
        
        import json
        data = json.loads(result.stdout)
        
        video_stream = next(
            (s for s in data.get("streams", []) if s.get("codec_type") == "video"),
            None
        )
        audio_stream = next(
            (s for s in data.get("streams", []) if s.get("codec_type") == "audio"),
            None
        )
        
        return {
            "duration": float(data.get("format", {}).get("duration", 0)),
            "file_size": int(data.get("format", {}).get("size", 0)),
            "bitrate": data.get("format", {}).get("bit_rate", "unknown"),
            "video": {
                "codec": video_stream.get("codec_name", "unknown") if video_stream else "none",
                "resolution": f"{video_stream.get('width')}x{video_stream.get('height')}" if video_stream else "none",
                "fps": _parse_fps(video_stream.get("r_frame_rate")) if video_stream else 0,
                "pix_fmt": video_stream.get("pix_fmt", "unknown") if video_stream else "none",
            } if video_stream else None,
            "audio": {
                "codec": audio_stream.get("codec_name", "unknown") if audio_stream else "none",
                "sample_rate": audio_stream.get("sample_rate", 0) if audio_stream else 0,
                "channels": audio_stream.get("channels", 0) if audio_stream else 0,
            } if audio_stream else None,
        }
    except Exception as e:
        return {"error": str(e)}


def _parse_fps(fps_str: str) -> float:
    """Parse FPS string like '30000/1001' to float."""
    if not fps_str:
        return 0.0
    try:
        if "/" in fps_str:
            num, den = fps_str.split("/")
            return float(num) / float(den)
        return float(fps_str)
    except (ValueError, ZeroDivisionError):
        return 0.0


def trim_video(input_path: str, output_path: str, start: float, end: float) -> bool:
    """Trim video to specified time range using FFmpeg."""
    try:
        duration = end - start
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(start),
            "-i", input_path,
            "-t", str(duration),
            "-c", "copy",
            output_path,
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Trim failed: {e.stderr.decode() if e.stderr else str(e)}")
        return False


def change_resolution(
    input_path: str,
    output_path: str,
    width: int,
    height: int,
    maintain_aspect: bool = True,
) -> bool:
    """Change video resolution with optional aspect ratio preservation."""
    try:
        if maintain_aspect:
            scale_filter = f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
        else:
            scale_filter = f"scale={width}:{height}"
        
        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vf", scale_filter,
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "23",
            output_path,
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Resolution change failed: {e.stderr.decode() if e.stderr else str(e)}")
        return False


def extract_audio(input_path: str, output_path: str, format: str = "mp3") -> bool:
    """Extract audio track from video."""
    try:
        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vn",
            "-acodec", "libmp3lame" if format == "mp3" else "copy",
            output_path,
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False


def concat_videos(input_paths: list[str], output_path: str) -> bool:
    """Concatenate multiple video files into one."""
    try:
        # Create concat file list
        concat_file = tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        )
        for path in input_paths:
            concat_file.write(f"file '{path}'\n")
        concat_file.close()
        
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", concat_file.name,
            "-c", "copy",
            output_path,
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        
        os.unlink(concat_file.name)
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Concat failed: {e.stderr.decode() if e.stderr else str(e)}")
        return False


def generate_thumbnail(
    video_path: str,
    output_path: str,
    timestamp: float = 0.0,
    width: int = 1280,
) -> bool:
    """Generate thumbnail image from video at specified timestamp."""
    try:
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(timestamp),
            "-i", video_path,
            "-vframes", "1",
            "-vf", f"scale={width}:-1",
            output_path,
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False


def detect_scenes(
    video_path: str,
    threshold: float = 0.3,
) -> list[float]:
    """
    Detect scene changes in video using FFmpeg's scene detection filter.
    
    Returns list of timestamps where scene changes occur.
    """
    try:
        cmd = [
            "ffmpeg",
            "-i", video_path,
            "-vf", f"select='gt(scene,{threshold})',metadata=print",
            "-vsync", "vfr",
            "-f", "null",
            "-",
        ]
        # This is a simplified version; production would parse stderr for scene info
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        scenes = []
        for line in result.stderr.split("\n"):
            if "pts_time:" in line:
                t = line.split("pts_time:")[1].strip()
                try:
                    scenes.append(float(t))
                except ValueError:
                    pass
        
        return scenes
    except Exception as e:
        logger.error(f"Scene detection failed: {e}")
        return []


def apply_text_overlay(
    input_path: str,
    output_path: str,
    text: str,
    start_time: float = 0,
    duration: float = 5,
    position: str = "bottom",
    font_size: int = 24,
    font_color: str = "white",
) -> bool:
    """Apply text overlay to video."""
    try:
        position_map = {
            "top": "x=(w-text_w)/2:y=text_h",
            "center": "x=(w-text_w)/2:y=(h-text_h)/2",
            "bottom": "x=(w-text_w)/2:y=h-text_h-20",
        }
        pos = position_map.get(position, position_map["bottom"])
        
        drawtext = (
            f"drawtext=text='{text}':fontsize={font_size}:fontcolor={font_color}:"
            f"{pos}:enable='between(t,{start_time},{start_time + duration})'"
        )
        
        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vf", drawtext,
            "-c:a", "copy",
            output_path,
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False