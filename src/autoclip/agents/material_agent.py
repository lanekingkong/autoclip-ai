"""
AutoClip AI - Material Agent
Responsible for searching, collecting, and organizing visual/audio assets.
Runs in parallel with ScriptAgent where possible for maximum efficiency.
"""

import asyncio
from typing import Optional
from pathlib import Path
from loguru import logger


class MaterialAgent:
    """
    Material Agent - Asset Collection & Organization.
    
    Responsibilities:
    - Search stock footage libraries for matching visuals
    - Generate AI images/video clips when stock unavailable
    - Download and organize audio assets (music, SFX)
    - Manage local asset cache
    - Provide asset metadata to EditorAgent
    
    Parallel execution model: Visual and Audio collection run concurrently.
    """
    
    ASSET_SOURCES = {
        "stock_footage": ["pexels", "pixabay", "coverr"],
        "ai_generated": ["stable_diffusion", "dalle", "midjourney"],
        "screen_recording": ["obs", "local_capture"],
        "music": ["epidemic_sound", "artlist", "ai_generated_music"],
        "sfx": ["freesound", "zapsplat"],
    }
    
    def __init__(self, config):
        self.config = config
        self.cache_dir = Path(config.pipeline.cache_dir) / "materials"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    async def collect(self, script: Optional[dict] = None, topic_analysis: Optional[dict] = None) -> dict:
        """
        Collect all required materials based on script requirements.
        
        Runs visual and audio collection in parallel.
        
        Returns:
            dict with organized material inventory
        """
        logger.info("MaterialAgent collecting assets")
        
        if not script:
            logger.warning("No script provided, using topic analysis only")
            return self._empty_inventory()
        
        visual_requirements = script.get("visual_requirements", {})
        scenes = script.get("scenes", [])
        music_cues = script.get("music_cues", [])
        
        # Collect visual and audio assets in parallel
        visual_task = self._collect_visuals(scenes, visual_requirements)
        audio_task = self._collect_audio(music_cues)
        
        visual_assets, audio_assets = await asyncio.gather(visual_task, audio_task)
        
        return {
            "visual_assets": visual_assets,
            "audio_assets": audio_assets,
            "total_assets": len(visual_assets) + len(audio_assets),
            "asset_manifest": self._generate_manifest(visual_assets, audio_assets),
        }
    
    async def _collect_visuals(self, scenes: list, requirements: dict) -> list[dict]:
        """Collect visual assets for each scene."""
        visual_assets = []
        
        for scene in scenes:
            required = scene.get("required_assets", [])
            scene_id = scene.get("id", 0)
            
            for asset_type in required:
                asset = await self._find_or_generate_visual(asset_type, scene, requirements)
                if asset:
                    asset["scene_id"] = scene_id
                    visual_assets.append(asset)
        
        logger.info(f"Collected {len(visual_assets)} visual assets")
        return visual_assets
    
    async def _collect_audio(self, music_cues: list) -> list[dict]:
        """Collect audio assets (music and SFX)."""
        audio_assets = []
        
        for cue in music_cues:
            if cue.get("action") == "start":
                audio_assets.append({
                    "type": "background_music",
                    "intensity": cue.get("intensity", "medium"),
                    "duration": 0,
                    "source": "ai_generated_music",
                    "file_path": "",
                })
            elif cue.get("action") == "transition":
                audio_assets.append({
                    "type": "transition_sfx",
                    "intensity": cue.get("intensity", "medium"),
                    "duration": 2,
                    "source": "freesound",
                    "file_path": "",
                })
        
        logger.info(f"Collected {len(audio_assets)} audio assets")
        return audio_assets
    
    async def _find_or_generate_visual(
        self, asset_type: str, scene: dict, requirements: dict
    ) -> Optional[dict]:
        """Find matching visual from cache/sources or generate via AI."""
        cache_key = f"{asset_type}_{scene.get('id')}"
        
        # Check cache first
        cached = self._check_cache(cache_key)
        if cached:
            return cached
        
        # Search stock footage
        result = await self._search_stock_footage(
            query=scene.get("visual_description", ""),
            asset_type=asset_type
        )
        
        if not result:
            # Fallback: generate via AI
            result = await self._generate_ai_visual(
                prompt=scene.get("visual_description", ""),
                style=requirements.get("color_grade", "neutral")
            )
        
        if result:
            self._cache_asset(cache_key, result)
        
        return result
    
    async def _search_stock_footage(self, query: str, asset_type: str) -> Optional[dict]:
        """Search stock footage libraries for matching content."""
        # Placeholder for actual API integration
        logger.debug(f"Searching stock footage: {query[:50]}")
        return None
    
    async def _generate_ai_visual(self, prompt: str, style: str) -> Optional[dict]:
        """Generate visual content using AI models."""
        logger.debug(f"Generating AI visual: {prompt[:50]}")
        return {
            "type": "ai_generated",
            "prompt": prompt,
            "style": style,
            "file_path": str(self.cache_dir / f"gen_{hash(prompt)}.png"),
            "resolution": "1920x1080",
        }
    
    def _check_cache(self, key: str) -> Optional[dict]:
        """Check if asset exists in local cache."""
        cache_file = self.cache_dir / f"{key}.json"
        if cache_file.exists():
            import json
            with open(cache_file, "r") as f:
                return json.load(f)
        return None
    
    def _cache_asset(self, key: str, asset: dict):
        """Cache asset metadata."""
        cache_file = self.cache_dir / f"{key}.json"
        import json
        with open(cache_file, "w") as f:
            json.dump(asset, f, indent=2)
    
    def _generate_manifest(self, visuals: list, audio: list) -> dict:
        """Generate an organized manifest of all collected assets."""
        return {
            "total_count": len(visuals) + len(audio),
            "visual_count": len(visuals),
            "audio_count": len(audio),
            "by_scene": {},
            "by_type": {},
            "storage_path": str(self.cache_dir),
        }
    
    def _empty_inventory(self) -> dict:
        """Return empty inventory when no script is available."""
        return {
            "visual_assets": [],
            "audio_assets": [],
            "total_assets": 0,
            "asset_manifest": {"total_count": 0},
        }
    
    def clear_cache(self):
        """Clear the material cache."""
        import shutil
        if self.cache_dir.exists():
            shutil.rmtree(self.cache_dir)
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Material cache cleared")