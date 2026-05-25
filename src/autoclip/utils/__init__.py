"""
AutoClip AI - Utils Module
Shared utilities for video/audio processing, LLM interaction, and more.
"""

from autoclip.utils.media_utils import (
    get_video_info,
    trim_video,
    change_resolution,
    extract_audio,
    concat_videos,
    generate_thumbnail,
    detect_scenes,
    apply_text_overlay,
)

__all__ = [
    "get_video_info",
    "trim_video",
    "change_resolution",
    "extract_audio",
    "concat_videos",
    "generate_thumbnail",
    "detect_scenes",
    "apply_text_overlay",
]