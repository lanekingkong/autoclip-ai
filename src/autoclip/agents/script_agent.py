"""
AutoClip AI - Script Agent
Responsible for writing production scripts with scene descriptions,
narration text, visual cues, and timing information.
"""

from typing import Optional
from loguru import logger


class ScriptAgent:
    """
    Script Agent - Production Script Writer.
    
    Responsibilities:
    - Convert creative direction into detailed production script
    - Generate scene-by-scene descriptions
    - Write narration / voiceover text
    - Specify visual and audio requirements per scene
    - Calculate scene timing and transitions
    """
    
    def __init__(self, config):
        self.config = config
        self.llm_config = config.llm
    
    async def write(
        self,
        topic_analysis: Optional[dict] = None,
        style: str = "auto",
        duration: Optional[float] = None,
    ) -> dict:
        """
        Write a production script based on creative direction.
        
        Args:
            topic_analysis: Director agent's creative analysis
            style: Visual/editing style preset
            duration: Target duration in minutes
            
        Returns:
            dict with full production script
        """
        logger.info("ScriptAgent writing production script")
        
        if not topic_analysis:
            logger.warning("No topic analysis provided, generating from scratch")
            topic_analysis = {}
        
        # Generate script using LLM
        script = await self._generate_script(topic_analysis, style, duration)
        
        # Validate script structure
        script = self._validate_and_fix(script)
        
        # Format for downstream consumption
        return {
            "title": script.get("title", ""),
            "description": script.get("description", ""),
            "total_duration_seconds": script.get("total_duration_seconds", 0),
            "scenes": script.get("scenes", []),
            "narration": script.get("narration", ""),
            "subtitles": script.get("subtitles", []),
            "music_cues": script.get("music_cues", []),
            "visual_requirements": script.get("visual_requirements", {}),
            "metadata": {
                "style": style,
                "source_analysis": topic_analysis.get("core_theme", ""),
                "generated_at": None,
            },
        }
    
    async def _generate_script(self, analysis: dict, style: str, duration: Optional[float]) -> dict:
        """
        Use LLM to generate detailed production script.
        
        Generates:
        - Scene breakdown with timing
        - Narration text per scene
        - Visual descriptions for MaterialAgent
        - Music and sound effect cues
        - Subtitle timing
        """
        theme = analysis.get("core_theme", "Untitled Video")
        structure = analysis.get("structure_plan", {})
        target_duration = duration or 5.0
        
        total_seconds = target_duration * 60
        
        # Hook scene (10% of duration)
        hook_duration = total_seconds * (structure.get("hook", {}).get("duration_pct", 10) / 100)
        body_duration = total_seconds * (structure.get("body", {}).get("duration_pct", 75) / 100)
        cta_duration = total_seconds * (structure.get("cta", {}).get("duration_pct", 15) / 100)
        
        return {
            "title": f"AutoClip: {theme}",
            "description": f"AI-generated video about {theme}",
            "total_duration_seconds": total_seconds,
            "scenes": [
                {
                    "id": 1,
                    "name": "Hook",
                    "duration_seconds": hook_duration,
                    "type": "intro",
                    "visual_description": "Attention-grabbing opening with bold visuals",
                    "text_overlay": theme,
                    "transition_in": "fade",
                    "transition_out": "dissolve",
                    "required_assets": ["title_card", "hook_visual"],
                },
                {
                    "id": 2,
                    "name": "Main Content",
                    "duration_seconds": body_duration,
                    "type": "body",
                    "visual_description": f"Core message delivery: {theme}",
                    "text_overlay": "Key points overlay",
                    "transition_in": "dissolve",
                    "transition_out": "dissolve",
                    "required_assets": ["content_visuals", "b-roll"],
                },
                {
                    "id": 3,
                    "name": "Call to Action",
                    "duration_seconds": cta_duration,
                    "type": "outro",
                    "visual_description": "Closing with CTA and branding",
                    "text_overlay": "Subscribe / Follow / Learn More",
                    "transition_in": "dissolve",
                    "transition_out": "fade",
                    "required_assets": ["cta_card", "brand_logo"],
                },
            ],
            "narration": f"This is an AI-generated video about {theme}. [Narration to be generated by LLM]",
            "subtitles": [],
            "music_cues": [
                {"timestamp": 0, "action": "start", "intensity": "medium"},
                {"timestamp": hook_duration, "action": "transition", "intensity": "high"},
                {"timestamp": hook_duration + body_duration, "action": "fade_out", "intensity": "low"},
            ],
            "visual_requirements": {
                "total_assets_needed": 5,
                "suggested_sources": ["stock_footage", "ai_generated", "screen_recording"],
                "color_grade": analysis.get("visual_style_guide", {}).get("color_palette", "neutral"),
            },
        }
    
    def _validate_and_fix(self, script: dict) -> dict:
        """Validate script structure and fix common issues."""
        # Ensure scenes have all required fields
        for scene in script.get("scenes", []):
            scene.setdefault("id", 0)
            scene.setdefault("duration_seconds", 10)
            scene.setdefault("type", "body")
            scene.setdefault("required_assets", [])
        
        # Validate total duration matches scene sum
        scene_total = sum(s.get("duration_seconds", 0) for s in script.get("scenes", []))
        if abs(scene_total - script.get("total_duration_seconds", 0)) > 1:
            script["total_duration_seconds"] = scene_total
        
        return script