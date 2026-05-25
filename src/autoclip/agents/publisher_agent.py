"""
AutoClip AI - Publisher Agent
Responsible for multi-platform video publishing with platform-specific optimization.
Handles YouTube, TikTok, Bilibili, Douyin, and other social platforms.
"""

import asyncio
from typing import Optional
from pathlib import Path
from loguru import logger


class PublisherAgent:
    """
    Publisher Agent - Multi-platform Video Publishing.
    
    Responsibilities:
    - Platform-specific video optimization (format, resolution, duration)
    - Metadata generation (title, description, tags, thumbnails)
    - API integration with platform publishing services
    - Schedule publishing for optimal timing
    - Track publishing status and analytics
    """
    
    PLATFORM_CONFIGS = {
        "youtube": {
            "max_duration": 43200,  # 12 hours
            "max_file_size": 256,  # GB
            "supported_formats": ["mp4", "mov", "avi"],
            "optimal_resolution": "1920x1080",
            "aspect_ratio": "16:9",
            "title_max_length": 100,
            "description_max_length": 5000,
            "tags_max": 500,
            "category_required": True,
        },
        "tiktok": {
            "max_duration": 180,  # 3 minutes
            "max_file_size": 287.6,  # MB
            "supported_formats": ["mp4", "mov"],
            "optimal_resolution": "1080x1920",
            "aspect_ratio": "9:16",
            "title_max_length": 150,
            "description_max_length": 2200,
            "hashtags_max": 100,
            "sound_required": True,
        },
        "bilibili": {
            "max_duration": 1800,  # 30 minutes
            "max_file_size": 8,  # GB
            "supported_formats": ["mp4", "flv"],
            "optimal_resolution": "1920x1080",
            "aspect_ratio": "16:9",
            "title_max_length": 80,
            "description_max_length": 2000,
            "tags_max": 20,
            "category_required": True,
        },
        "douyin": {
            "max_duration": 60,  # 1 minute
            "max_file_size": 200,  # MB
            "supported_formats": ["mp4", "mov"],
            "optimal_resolution": "1080x1920",
            "aspect_ratio": "9:16",
            "title_max_length": 30,
            "description_max_length": 1000,
            "hashtags_max": 30,
            "sound_required": True,
        },
    }
    
    def __init__(self, config):
        self.config = config
        self.publishing_config = config.publishing
    
    async def publish(
        self,
        video_path: Optional[str] = None,
        script: Optional[dict] = None,
        platforms: Optional[list[str]] = None,
        quality_report: Optional[dict] = None,
    ) -> dict:
        """
        Publish video to multiple platforms with platform-specific optimization.
        
        Args:
            video_path: Path to final video file
            script: Production script for metadata
            platforms: List of target platforms
            quality_report: Quality check results
            
        Returns:
            dict with publishing results for each platform
        """
        logger.info(f"PublisherAgent publishing to platforms: {platforms}")
        
        if not video_path or not Path(video_path).exists():
            return self._error_result("Video file not found")
        
        if not platforms:
            platforms = self.publishing_config.platforms
        
        results = {}
        
        for platform in platforms:
            if platform not in self.PLATFORM_CONFIGS:
                logger.warning(f"Unsupported platform: {platform}")
                results[platform] = {"status": "skipped", "reason": "unsupported_platform"}
                continue
            
            try:
                platform_result = await self._publish_to_platform(
                    platform, video_path, script, quality_report
                )
                results[platform] = platform_result
            except Exception as e:
                logger.error(f"Failed to publish to {platform}: {e}")
                results[platform] = {"status": "failed", "error": str(e)}
        
        return {
            "total_platforms": len(platforms),
            "successful": sum(1 for r in results.values() if r.get("status") == "success"),
            "failed": sum(1 for r in results.values() if r.get("status") == "failed"),
            "platform_results": results,
            "summary": self._generate_summary(results),
        }
    
    async def _publish_to_platform(
        self, platform: str, video_path: str, script: dict, quality_report: dict
    ) -> dict:
        """Publish video to a specific platform."""
        config = self.PLATFORM_CONFIGS[platform]
        
        # Step 1: Validate video meets platform requirements
        validation = await self._validate_for_platform(platform, video_path, config)
        if not validation.get("valid", False):
            return {"status": "failed", "reason": "validation_failed", "details": validation}
        
        # Step 2: Generate platform-specific metadata
        metadata = await self._generate_metadata(platform, script, quality_report)
        
        # Step 3: Optimize video for platform (transcode if needed)
        optimized_path = await self._optimize_for_platform(platform, video_path, config)
        
        # Step 4: Generate thumbnail
        thumbnail_path = await self._generate_thumbnail(platform, optimized_path, script)
        
        # Step 5: Publish via API
        publish_result = await self._call_platform_api(platform, {
            "video_path": optimized_path,
            "thumbnail_path": thumbnail_path,
            "metadata": metadata,
        })
        
        return {
            "status": "success",
            "video_url": publish_result.get("url", ""),
            "video_id": publish_result.get("id", ""),
            "metadata": metadata,
            "optimization_details": {
                "original_size": Path(video_path).stat().st_size,
                "optimized_size": Path(optimized_path).stat().st_size if optimized_path else 0,
            },
        }
    
    async def _validate_for_platform(self, platform: str, video_path: str, config: dict) -> dict:
        """Validate video meets platform requirements."""
        import cv2
        
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps if fps > 0 else 0
        cap.release()
        
        file_size = Path(video_path).stat().st_size / (1024 * 1024)  # MB
        
        issues = []
        
        # Duration check
        if duration > config["max_duration"]:
            issues.append(f"Duration {duration}s exceeds max {config['max_duration']}s")
        
        # File size check
        if file_size > config["max_file_size"]:
            issues.append(f"File size {file_size:.1f}MB exceeds max {config['max_file_size']}MB")
        
        # Aspect ratio check
        target_ratio = config["aspect_ratio"]
        video_ratio = f"{width}:{height}"
        if video_ratio != target_ratio:
            issues.append(f"Aspect ratio {video_ratio} doesn't match platform requirement {target_ratio}")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "video_info": {
                "resolution": f"{width}x{height}",
                "duration": duration,
                "file_size_mb": file_size,
                "fps": fps,
            },
        }
    
    async def _generate_metadata(self, platform: str, script: dict, quality_report: dict) -> dict:
        """Generate platform-specific metadata (title, description, tags)."""
        title = script.get("title", "AutoClip AI Generated Video") if script else "AutoClip AI Video"
        description = script.get("description", "") if script else ""
        
        config = self.PLATFORM_CONFIGS[platform]
        
        # Truncate to platform limits
        title = title[:config["title_max_length"]]
        description = description[:config["description_max_length"]]
        
        # Generate tags based on content
        tags = self._generate_tags(script, platform)
        if platform in ["tiktok", "douyin"]:
            tags = [f"#{tag}" for tag in tags]
        
        return {
            "title": title,
            "description": description,
            "tags": tags[:config.get("tags_max", 500)],
            "category": "Technology" if platform == "youtube" else None,
            "privacy": "public",
            "schedule_time": None,
        }
    
    def _generate_tags(self, script: dict, platform: str) -> list[str]:
        """Generate relevant tags for the video."""
        base_tags = ["autoclip", "ai", "video", "generated", "automation"]
        
        if script:
            title = script.get("title", "").lower()
            for word in title.split():
                if len(word) > 3 and word.isalpha():
                    base_tags.append(word)
        
        # Platform-specific tags
        if platform == "youtube":
            base_tags.extend(["youtuber", "contentcreation", "editing"])
        elif platform in ["tiktok", "douyin"]:
            base_tags.extend(["fyp", "viral", "trending", "shortvideo"])
        elif platform == "bilibili":
            base_tags.extend(["b站", "创作", "视频制作"])
        
        return list(set(base_tags))[:20]
    
    async def _optimize_for_platform(self, platform: str, video_path: str, config: dict) -> str:
        """Optimize video for platform requirements (transcode if needed)."""
        # Placeholder - in production, would use FFmpeg to transcode
        return video_path
    
    async def _generate_thumbnail(self, platform: str, video_path: str, script: dict) -> Optional[str]:
        """Generate platform-appropriate thumbnail."""
        # Placeholder - would extract frame and add text overlay
        return None
    
    async def _call_platform_api(self, platform: str, data: dict) -> dict:
        """Call platform API to publish video."""
        # Placeholder - would integrate with actual platform APIs
        logger.info(f"Would publish to {platform} API: {data.get('metadata', {}).get('title')}")
        return {
            "url": f"https://{platform}.com/video/placeholder",
            "id": "placeholder_id",
        }
    
    def _generate_summary(self, results: dict) -> str:
        """Generate human-readable publishing summary."""
        successful = sum(1 for r in results.values() if r.get("status") == "success")
        total = len(results)
        
        if successful == total:
            return f"Successfully published to all {total} platforms"
        elif successful > 0:
            return f"Published to {successful} out of {total} platforms"
        else:
            return "Publishing failed on all platforms"
    
    def _error_result(self, error_msg: str) -> dict:
        """Generate error result when video is unavailable."""
        return {
            "total_platforms": 0,
            "successful": 0,
            "failed": 0,
            "platform_results": {},
            "summary": f"Error: {error_msg}",
        }