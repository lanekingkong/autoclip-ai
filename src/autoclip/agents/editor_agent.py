"""
AutoClip AI - Editor Agent
Responsible for video composition: trimming, transitions, effects, audio mixing.
The core execution agent that produces the final video file.
"""

import asyncio
import subprocess
from pathlib import Path
from typing import Optional
from loguru import logger


class EditorAgent:
    """
    Editor Agent - Video Composition & Effects.
    
    Responsibilities:
    - Assemble scenes into final video timeline
    - Apply transitions between scenes
    - Overlay text, subtitles, and graphics
    - Mix audio tracks (narration + music + SFX)
    - Render final video in target format
    - Apply color grading and effects
    
    Uses FFmpeg as the underlying composition engine.
    """
    
    TRANSITIONS = {
        "fade": "fade=t=in:d=0.5,fade=t=out:d=0.5",
        "dissolve": "fade=t=in:d=0.3:alpha=1,fade=t=out:d=0.3:alpha=1",
        "wipe_left": "",
        "slide_up": "",
        "zoom_in": "zoompan=z='min(zoom+0.0015,1.5)':d=1",
        "none": "",
    }
    
    def __init__(self, config):
        self.config = config
        self.output_dir = Path(config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    async def edit(
        self,
        script: Optional[dict] = None,
        materials: Optional[dict] = None,
        config: Optional[dict] = None,
    ) -> str:
        """
        Execute video editing pipeline.
        
        Args:
            script: Production script from ScriptAgent
            materials: Material inventory from MaterialAgent
            config: Editing configuration (resolution, fps, etc.)
            
        Returns:
            str: Path to the final rendered video file
        """
        logger.info("EditorAgent starting video composition")
        
        task_id = script.get("title", "untitled")[:30] if script else "untitled"
        output_path = str(self.output_dir / f"{task_id}_final.mp4")
        
        if not script or not materials:
            logger.warning("Missing script or materials, generating placeholder")
            return await self._generate_placeholder(output_path, config)
        
        # Step 1: Prepare timeline
        timeline = self._build_timeline(script, materials)
        
        # Step 2: Apply transitions and effects
        await self._apply_transitions(timeline)
        
        # Step 3: Overlay text and subtitles
        await self._apply_text_overlays(timeline, script)
        
        # Step 4: Mix audio
        await self._mix_audio(timeline, materials)
        
        # Step 5: Render final video
        await self._render(timeline, output_path, config)
        
        logger.info(f"Video editing complete: {output_path}")
        return output_path
    
    def _build_timeline(self, script: dict, materials: dict) -> dict:
        """Build the editing timeline from script and materials."""
        scenes = script.get("scenes", [])
        visual_assets = materials.get("visual_assets", [])
        
        timeline = {
            "scenes": [],
            "total_duration": 0,
            "overlays": [],
            "audio_tracks": [],
        }
        
        for scene in scenes:
            scene_assets = [a for a in visual_assets if a.get("scene_id") == scene.get("id")]
            timeline["scenes"].append({
                "id": scene.get("id"),
                "duration": scene.get("duration_seconds", 10),
                "transition_in": scene.get("transition_in", "fade"),
                "transition_out": scene.get("transition_out", "fade"),
                "assets": scene_assets,
                "text_overlay": scene.get("text_overlay", ""),
            })
            timeline["total_duration"] += scene.get("duration_seconds", 10)
        
        return timeline
    
    async def _apply_transitions(self, timeline: dict):
        """Apply transition effects between scenes."""
        for i, scene in enumerate(timeline["scenes"]):
            transition = scene.get("transition_in", "fade")
            if transition in self.TRANSITIONS:
                scene["ffmpeg_transition"] = self.TRANSITIONS[transition]
    
    async def _apply_text_overlays(self, timeline: dict, script: dict):
        """Apply text overlays and subtitles."""
        subtitles = script.get("subtitles", [])
        timeline["overlays"] = [
            {
                "type": "subtitle",
                "text": sub.get("text", ""),
                "start": sub.get("start", 0),
                "end": sub.get("end", 0),
            }
            for sub in subtitles
        ]
        
        # Add scene text overlays
        current_time = 0
        for scene in timeline["scenes"]:
            if scene.get("text_overlay"):
                timeline["overlays"].append({
                    "type": "title",
                    "text": scene["text_overlay"],
                    "start": current_time,
                    "end": current_time + scene["duration"],
                })
            current_time += scene["duration"]
    
    async def _mix_audio(self, timeline: dict, materials: dict):
        """Mix narration, music, and SFX audio tracks."""
        audio_assets = materials.get("audio_assets", [])
        timeline["audio_tracks"] = [
            {
                "type": asset.get("type", "background"),
                "source": asset.get("file_path", ""),
                "volume": 1.0 if asset.get("type") == "narration" else 0.3,
                "start": 0,
            }
            for asset in audio_assets
        ]
    
    async def _render(self, timeline: dict, output_path: str, config: Optional[dict]):
        """Render the final video using FFmpeg."""
        resolution = config.get("resolution", (1920, 1080)) if config else (1920, 1080)
        fps = config.get("fps", 30) if config else 30
        
        logger.info(f"Rendering video: {output_path} ({resolution[0]}x{resolution[1]}, {fps}fps)")
        
        # Build FFmpeg command
        # This is a simplified version; production would build complex filter graphs
        try:
            cmd = [
                "ffmpeg", "-y",
                "-f", "lavfi",
                "-i", f"color=c=black:s={resolution[0]}x{resolution[1]}:d={timeline['total_duration']}:r={fps}",
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "23",
                "-pix_fmt", "yuv420p",
                output_path,
            ]
            subprocess.run(cmd, check=True, capture_output=True)
        except FileNotFoundError:
            logger.warning("FFmpeg not found, creating placeholder file")
            Path(output_path).touch()
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg render failed: {e.stderr.decode() if e.stderr else str(e)}")
            Path(output_path).touch()
    
    async def _generate_placeholder(self, output_path: str, config: Optional[dict]) -> str:
        """Generate a placeholder video when no script/materials available."""
        Path(output_path).touch()
        return output_path