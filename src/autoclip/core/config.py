"""
AutoClip AI - Core Configuration Module
Manages all configuration settings for the multi-agent video production pipeline.
"""

import os
from pathlib import Path
from typing import Optional, Literal
from pydantic_settings import BaseSettings
from pydantic import Field


class LLMConfig(BaseSettings):
    """Language Model configuration for agents."""
    provider: Literal["openai", "anthropic", "local", "custom"] = "openai"
    api_key: str = Field(default="", env="AUTOCLIP_LLM_API_KEY")
    api_base: str = Field(default="https://api.openai.com/v1", env="AUTOCLIP_LLM_API_BASE")
    model: str = Field(default="gpt-4o", env="AUTOCLIP_LLM_MODEL")
    temperature: float = 0.7
    max_tokens: int = 4096
    timeout: int = 120

    class Config:
        env_prefix = "AUTOCLIP_LLM_"
        env_file = ".env"
        extra = "allow"


class VideoConfig(BaseSettings):
    """Video processing configuration."""
    default_fps: int = 30
    default_resolution: tuple = (1920, 1080)
    default_codec: str = "h264"
    default_bitrate: str = "8M"
    supported_formats: list[str] = ["mp4", "mov", "avi", "mkv", "webm"]
    max_input_size_mb: int = 5000
    temp_dir: str = "./temp/video"

    class Config:
        env_prefix = "AUTOCLIP_VIDEO_"
        extra = "allow"


class AudioConfig(BaseSettings):
    """Audio processing configuration."""
    default_sample_rate: int = 44100
    default_channels: int = 2
    supported_formats: list[str] = ["mp3", "wav", "aac", "flac", "ogg", "m4a"]
    speech_model: str = "whisper-large-v3"
    tts_model: str = "openai-tts"
    tts_voice: str = "alloy"

    class Config:
        env_prefix = "AUTOCLIP_AUDIO_"
        extra = "allow"


class PluginConfig(BaseSettings):
    """Plugin ecosystem configuration."""
    plugins_dir: str = "./plugins"
    enabled_plugins: list[str] = []
    auto_discover: bool = True
    marketplace_url: str = "https://plugins.autoclip.ai"
    max_plugin_size_mb: int = 500
    sandbox_mode: bool = True

    class Config:
        env_prefix = "AUTOCLIP_PLUGIN_"
        extra = "allow"


class PipelineConfig(BaseSettings):
    """Production pipeline configuration."""
    max_concurrent_jobs: int = 5
    job_timeout_minutes: int = 120
    auto_cleanup_hours: int = 24
    enable_caching: bool = True
    cache_dir: str = "./cache"
    checkpoint_enabled: bool = True
    checkpoint_dir: str = "./checkpoints"

    class Config:
        env_prefix = "AUTOCLIP_PIPELINE_"
        extra = "allow"


class PublishingConfig(BaseSettings):
    """Multi-platform publishing configuration."""
    platforms: list[str] = ["youtube", "bilibili", "tiktok", "douyin"]
    youtube_api_key: str = Field(default="", env="AUTOCLIP_YOUTUBE_API_KEY")
    bilibili_access_token: str = Field(default="", env="AUTOCLIP_BILIBILI_TOKEN")
    auto_generate_description: bool = True
    auto_generate_thumbnail: bool = True
    schedule_publish: bool = False
    max_retries: int = 3

    class Config:
        env_prefix = "AUTOCLIP_PUB_"
        extra = "allow"


class AutoClipConfig(BaseSettings):
    """Master configuration aggregating all sub-configs."""
    project_name: str = "AutoClip AI"
    version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"
    workspace_dir: str = "./workspace"
    output_dir: str = "./output"

    llm: LLMConfig = LLMConfig()
    video: VideoConfig = VideoConfig()
    audio: AudioConfig = AudioConfig()
    plugin: PluginConfig = PluginConfig()
    pipeline: PipelineConfig = PipelineConfig()
    publishing: PublishingConfig = PublishingConfig()

    class Config:
        env_prefix = "AUTOCLIP_"
        env_file = ".env"
        env_nested_delimiter = "__"
        extra = "allow"

    def ensure_directories(self):
        """Create all necessary directories."""
        dirs = [
            self.workspace_dir,
            self.output_dir,
            self.video.temp_dir,
            self.pipeline.cache_dir,
            self.pipeline.checkpoint_dir,
        ]
        for d in dirs:
            Path(d).mkdir(parents=True, exist_ok=True)


# Global configuration instance
config = AutoClipConfig()