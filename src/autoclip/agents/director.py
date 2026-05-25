"""
AutoClip AI - Director Agent
Responsible for creative vision, overall planning, and strategic direction.
The "brain" of the multi-agent system - sets the creative direction for all other agents.
"""

from typing import Optional
from loguru import logger


class DirectorAgent:
    """
    Director Agent - Creative Vision & Strategic Planning.
    
    Responsibilities:
    - Analyze user prompt and extract creative intent
    - Determine video style, tone, and pacing
    - Plan overall structure (intro, body, conclusion)
    - Set quality standards for downstream agents
    - Provide creative guardrails for ScriptAgent
    """
    
    STYLE_PRESETS = {
        "tech_product": {
            "tone": "professional, innovative",
            "pacing": "fast, dynamic",
            "transitions": "smooth, modern",
            "color_grade": "cool, blue-tinted",
            "music_style": "electronic, futuristic",
        },
        "travel_vlog": {
            "tone": "enthusiastic, personal",
            "pacing": "varied, natural",
            "transitions": "cinematic, smooth",
            "color_grade": "warm, vibrant",
            "music_style": "acoustic, upbeat",
        },
        "social_media_ad": {
            "tone": "engaging, punchy",
            "pacing": "very fast, hook-driven",
            "transitions": "snappy, energetic",
            "color_grade": "bold, high-contrast",
            "music_style": "pop, trendy",
        },
        "explainer": {
            "tone": "clear, educational",
            "pacing": "moderate, structured",
            "transitions": "clean, simple",
            "color_grade": "neutral, clean",
            "music_style": "ambient, minimal",
        },
        "brand_story": {
            "tone": "emotional, inspiring",
            "pacing": "slow build, crescendo",
            "transitions": "elegant, smooth",
            "color_grade": "cinematic, warm",
            "music_style": "orchestral, emotional",
        },
        "auto": {
            "tone": "adaptive",
            "pacing": "adaptive",
            "transitions": "adaptive",
            "color_grade": "adaptive",
            "music_style": "adaptive",
        },
    }
    
    PLATFORM_SPECS = {
        "youtube": {
            "optimal_duration": "8-15 minutes",
            "aspect_ratio": "16:9",
            "resolution": "1920x1080",
            "hook_window": "first 30 seconds critical",
        },
        "tiktok": {
            "optimal_duration": "15-60 seconds",
            "aspect_ratio": "9:16",
            "resolution": "1080x1920",
            "hook_window": "first 3 seconds critical",
        },
        "bilibili": {
            "optimal_duration": "5-15 minutes",
            "aspect_ratio": "16:9",
            "resolution": "1920x1080",
            "hook_window": "first 15 seconds critical",
        },
        "douyin": {
            "optimal_duration": "15-60 seconds",
            "aspect_ratio": "9:16",
            "resolution": "1080x1920",
            "hook_window": "first 3 seconds critical",
        },
    }
    
    def __init__(self, config):
        self.config = config
        self.llm_config = config.llm
    
    async def analyze(
        self,
        user_prompt: str,
        style: str = "auto",
        platforms: Optional[list[str]] = None,
        duration: Optional[float] = None,
    ) -> dict:
        """
        Analyze user prompt and generate creative direction.
        
        Args:
            user_prompt: Raw user input describing desired video
            style: Style preset name or "auto" for adaptive
            platforms: Target publishing platforms
            duration: Target duration in minutes
            
        Returns:
            dict with creative direction plan
        """
        logger.info(f"Director analyzing: '{user_prompt[:100]}...'")
        
        # Determine style preset
        style_config = self.STYLE_PRESETS.get(style, self.STYLE_PRESETS["auto"])
        
        # Platform-specific optimization
        platform_configs = {}
        if platforms:
            for p in platforms:
                if p in self.PLATFORM_SPECS:
                    platform_configs[p] = self.PLATFORM_SPECS[p]
        
        # Use LLM to analyze creative intent
        analysis = await self._llm_analyze(user_prompt, style_config, platform_configs)
        
        # Estimate optimal duration if not specified
        if not duration and platforms:
            analysis["suggested_duration_minutes"] = self._estimate_duration(platforms)
        
        return analysis
    
    async def _llm_analyze(self, prompt: str, style: dict, platforms: dict) -> dict:
        """
        Use LLM to deeply analyze creative intent.
        
        Extracts:
        - Core message / theme
        - Target audience
        - Emotional tone
        - Key visual elements needed
        - Storytelling structure recommendation
        """
        # In production, this would call the LLM API
        # For now, return structured analysis
        
        return {
            "core_theme": prompt,
            "style_config": style,
            "platform_configs": platforms,
            "target_audience": self._infer_audience(prompt),
            "emotional_arc": self._infer_emotional_arc(prompt),
            "visual_style_guide": {
                "color_palette": style.get("color_grade", "neutral"),
                "transition_style": style.get("transitions", "smooth"),
                "typography": "modern, clean",
                "motion_style": style.get("pacing", "moderate"),
            },
            "structure_plan": {
                "hook": {"duration_pct": 10, "goal": "capture attention immediately"},
                "body": {"duration_pct": 75, "goal": "deliver core message"},
                "cta": {"duration_pct": 15, "goal": "call to action"},
            },
            "mood_board_keywords": self._generate_mood_keywords(prompt, style),
        }
    
    def _infer_audience(self, prompt: str) -> str:
        """Infer target audience from prompt."""
        prompt_lower = prompt.lower()
        if any(w in prompt_lower for w in ["tech", "ai", "code", "developer"]):
            return "tech-savvy professionals, 25-45"
        elif any(w in prompt_lower for w in ["game", "gaming", "esports"]):
            return "gamers, 16-30"
        elif any(w in prompt_lower for w in ["tutorial", "learn", "how to"]):
            return "learners, students, 18-35"
        elif any(w in prompt_lower for w in ["product", "review", "unbox"]):
            return "consumers, shoppers, 20-40"
        return "general audience, 18-45"
    
    def _infer_emotional_arc(self, prompt: str) -> str:
        """Infer emotional journey of the video."""
        prompt_lower = prompt.lower()
        if any(w in prompt_lower for w in ["inspir", "motivat", "success"]):
            return "struggle → breakthrough → triumph"
        elif any(w in prompt_lower for w in ["tutorial", "explain", "guide"]):
            return "curiosity → understanding → confidence"
        elif any(w in prompt_lower for w in ["funny", "comedy", "entertain"]):
            return "setup → surprise → laughter"
        elif any(w in prompt_lower for w in ["review", "compar"]):
            return "skepticism → exploration → verdict"
        return "attention → engagement → satisfaction"
    
    def _generate_mood_keywords(self, prompt: str, style: dict) -> list[str]:
        """Generate mood board keywords for visual direction."""
        base = [style.get("tone", "neutral")]
        prompt_lower = prompt.lower()
        
        if "tech" in prompt_lower:
            base.extend(["futuristic", "minimal", "neon", "digital"])
        elif "nature" in prompt_lower or "travel" in prompt_lower:
            base.extend(["organic", "vast", "vibrant", "natural light"])
        elif "luxury" in prompt_lower or "premium" in prompt_lower:
            base.extend(["elegant", "golden", "dark", "metallic"])
        elif "sport" in prompt_lower or "action" in prompt_lower:
            base.extend(["dynamic", "high-energy", "bold", "motion blur"])
        
        return list(set(base))
    
    def _estimate_duration(self, platforms: list[str]) -> float:
        """Estimate optimal video duration based on platforms."""
        if "tiktok" in platforms or "douyin" in platforms:
            return 1.0
        elif "youtube" in platforms:
            return 10.0
        elif "bilibili" in platforms:
            return 8.0
        return 5.0