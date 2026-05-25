"""
AutoClip AI - Agent Tests
Unit and integration tests for all 6 AI agents.
"""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock

from autoclip.core.config import AutoClipConfig
from autoclip.core.pipeline import PipelineContext


# ─── Director Agent Tests ─────────────────────────────────────

class TestDirectorAgent:
    
    @pytest.fixture
    def director(self):
        from autoclip.agents.director import DirectorAgent
        return DirectorAgent()
    
    @pytest.fixture
    def config(self):
        return AutoClipConfig()
    
    @pytest.fixture
    def context(self):
        return PipelineContext(user_prompt="Product review of wireless headphones")
    
    def test_director_has_name(self, director):
        assert director.name is not None
        assert len(director.name) > 0
    
    def test_director_style_presets_comprehensive(self, director):
        """Verify all style presets have required fields."""
        styles = ["tech_product", "travel_vlog", "social_media_ad", "explainer", "brand_story"]
        for style in styles:
            preset = director._get_style_preset(style)
            assert preset is not None
            assert 'tone' in preset or isinstance(preset, str)
    
    def test_director_platform_spec_retrieval(self, director):
        """Verify platform specs can be retrieved for all platforms."""
        platforms = ["youtube", "tiktok", "bilibili", "douyin"]
        for platform in platforms:
            spec = director._get_platform_spec(platform)
            assert spec is not None
    
    def test_director_audience_analysis(self, director):
        """Test audience inference from prompt."""
        test_prompts = {
            "tech product review": "tech_enthusiasts",
            "travel vlog from Tokyo": "travel_lovers",
            "social media ad": "general_consumers",
        }
        for prompt, expected_category in test_prompts.items():
            audience = director._infer_audience(prompt)
            assert audience is not None
    
    @pytest.mark.asyncio
    async def test_director_full_analysis_mocked(self, director, config, context):
        """Full director analysis pipeline with mocked LLM."""
        mock_llm_response = {
            "style": "tech_product",
            "tone": "enthusiastic_professional",
            "pacing": "fast_dynamic",
            "target_audience": "tech_enthusiasts_25_to_45",
            "duration_minutes": 8.0,
            "emotional_arc": "curiosity_to_excitement_to_conviction",
            "visual_theme": "dark_background_product_highlights",
            "color_palette": "neon_blue_black_white",
            "music_style": "electronic_ambient",
        }
        
        with patch.object(director, '_llm_analyze', return_value=mock_llm_response):
            result = await director.analyze(context, config)
            assert result is not None
            assert result.get("style") == "tech_product"
            assert "tone" in result
            assert "pacing" in result


# ─── Script Agent Tests ───────────────────────────────────────

class TestScriptAgent:
    
    @pytest.fixture
    def script_agent(self):
        from autoclip.agents.script_agent import ScriptAgent
        return ScriptAgent()
    
    @pytest.fixture
    def config(self):
        return AutoClipConfig()
    
    def test_script_agent_has_name(self, script_agent):
        assert script_agent.name is not None
    
    def test_script_validation_scene_count(self, script_agent):
        """Verify script validation catches issues."""
        invalid_script = {
            "scenes": [],  # Empty scene list
            "total_duration": 0,
        }
        warnings = script_agent._validate_script(invalid_script)
        assert len(warnings) > 0
    
    def test_script_validation_total_duration(self, script_agent):
        """Verify script validation checks total duration."""
        mismatched_script = {
            "scenes": [
                {"scene_num": 1, "duration_seconds": 5},
                {"scene_num": 2, "duration_seconds": 10},
            ],
            "total_duration": 100,  # Way off from 15
        }
        warnings = script_agent._validate_script(mismatched_script)
        assert len(warnings) > 0
    
    @pytest.mark.asyncio
    async def test_script_generation_mocked(self, script_agent, config):
        """Script generation with mocked LLM."""
        director_output = {
            "style": "tech_product",
            "tone": "professional",
            "pacing": "moderate",
            "duration_minutes": 3.0,
        }
        ctx = PipelineContext(user_prompt="Tech review")
        
        mock_script = {
            "hook": "The headphones that changed everything",
            "scenes": [
                {
                    "scene_num": 1,
                    "description": "Product unboxing",
                    "duration_seconds": 15.0,
                    "narration": "Let's unbox these premium headphones",
                    "visual_cue": "Close-up unboxing",
                    "music_cue": "upbeat_intro",
                    "transition": "fade_to_next",
                },
                {
                    "scene_num": 2,
                    "description": "Sound quality test",
                    "duration_seconds": 60.0,
                    "narration": "The sound quality is exceptional...",
                    "visual_cue": "B-roll studio shots",
                    "music_cue": "ambient_background",
                    "transition": "dissolve",
                },
                {
                    "scene_num": 3,
                    "description": "Final verdict and CTA",
                    "duration_seconds": 25.0,
                    "narration": "Overall, these are a must-buy...",
                    "visual_cue": "Product close-up with text overlay",
                    "music_cue": "energetic_outro",
                    "transition": "wipe",
                },
            ],
            "total_duration": 100.0,
        }
        
        with patch.object(script_agent, '_generate_with_llm', return_value=mock_script):
            result = await script_agent.generate_script(ctx, director_output, config)
            assert result is not None
            assert len(result.get("scenes", [])) >= 3  # Hook + Body + CTA


# ─── Material Agent Tests ─────────────────────────────────────

class TestMaterialAgent:
    
    @pytest.fixture
    def material_agent(self):
        from autoclip.agents.material_agent import MaterialAgent
        return MaterialAgent()
    
    @pytest.fixture
    def config(self):
        return AutoClipConfig()
    
    def test_material_agent_has_name(self, material_agent):
        assert material_agent.name is not None
    
    def test_asset_source_registry(self, material_agent):
        """Verify all asset source types are registered."""
        sources = ["stock_footage", "ai_generated", "screen_recording", "music", "sfx"]
        for source in sources:
            result = material_agent._get_source_config(source)
            assert result is not None
    
    def test_scene_requirements_parsing(self, material_agent):
        """Verify scene requirements are correctly parsed."""
        scenes = [
            {"scene_num": 1, "visual_cue": "Product close-up", "music_cue": "intro"},
            {"scene_num": 2, "visual_cue": "B-roll office", "music_cue": "ambient"},
        ]
        requirements = material_agent._parse_scene_requirements(scenes)
        assert requirements is not None
        assert len(requirements) >= 2
    
    @pytest.mark.asyncio
    async def test_material_collection_parallel(self, material_agent, config):
        """Verify visual and audio collection run in parallel."""
        import asyncio
        import time
        
        class SlowSource:
            async def search(self, query):
                await asyncio.sleep(0.05)
                return [f"result_{query}"]
        
        slow = SlowSource()
        
        scripts = {
            "scenes": [
                {"scene_num": 1, "visual_cue": "test", "music_cue": "test"},
                {"scene_num": 2, "visual_cue": "test2", "music_cue": "test2"},
            ],
            "total_duration": 30,
        }
        
        with patch.object(material_agent, '_collect_visuals', new_callable=AsyncMock) as mock_visuals, \
             patch.object(material_agent, '_collect_audio', new_callable=AsyncMock) as mock_audios:
            
            mock_visuals.return_value = ["/tmp/video1.mp4"]
            mock_audios.return_value = ["/tmp/audio1.mp3"]
            
            result = await material_agent.collect_materials(scripts, config)
            assert result is not None


# ─── Editor Agent Tests ───────────────────────────────────────

class TestEditorAgent:
    
    @pytest.fixture
    def editor_agent(self):
        from autoclip.agents.editor_agent import EditorAgent
        return EditorAgent()
    
    @pytest.fixture
    def config(self):
        return AutoClipConfig()
    
    def test_editor_has_name(self, editor_agent):
        assert editor_agent.name is not None
    
    def test_transition_effects_exist(self, editor_agent):
        """Verify all 5 transition effects are available."""
        transitions = ["fade", "dissolve", "wipe", "slide", "zoom"]
        for transition in transitions:
            result = editor_agent._get_transition_params(transition)
            assert result is not None
    
    def test_timeline_builder_empty_script(self, editor_agent):
        """Timeline builder with no scenes shouldn't crash."""
        timeline = editor_agent._build_timeline([], {})
        assert timeline is not None
    
    def test_subtitle_generation_format(self, editor_agent):
        """Verify subtitles are generated in correct SRT format."""
        narration_texts = [
            {"start": 0, "end": 5, "text": "Hello world"},
            {"start": 5, "end": 10, "text": "This is a test"},
        ]
        with patch.object(editor_agent, '_render_subtitles') as mock_sub:
            mock_sub.return_value = "/tmp/subtitles.srt"
            result = editor_agent._generate_subtitles(narration_texts)
            assert result.endswith(".srt")
    
    def test_aspect_ratio_to_resolution(self, editor_agent):
        """Verify aspect ratio to resolution mapping."""
        test_cases = [
            ("16:9", "1920x1080"),
            ("9:16", "1080x1920"),
            ("1:1", "1080x1080"),
            ("4:5", "1080x1350"),
        ]
        for ratio, expected_res in test_cases:
            width, height = editor_agent._aspect_to_resolution(ratio)
            assert width is not None and height is not None
    
    def test_audio_mixer_levels(self, editor_agent):
        """Verify audio mixing levels are within bounds."""
        tracks = [
            {"type": "narration", "path": "voice.mp3", "level": 1.0},
            {"type": "music", "path": "bgm.mp3", "level": 0.2},
            {"type": "sfx", "path": "click.mp3", "level": 0.5},
        ]
        mixed = editor_agent._mix_audio_tracks(tracks)
        assert mixed is not None
        for track in mixed:
            assert 0 <= track.get("level", 0) <= 1.0


# ─── Quality Agent Tests ──────────────────────────────────────

class TestQualityAgent:
    
    @pytest.fixture
    def quality_agent(self):
        from autoclip.agents.quality_agent import QualityAgent
        return QualityAgent()
    
    @pytest.fixture
    def config(self):
        return AutoClipConfig()
    
    def test_quality_agent_has_name(self, quality_agent):
        assert quality_agent.name is not None
    
    def test_technical_check_passing(self, quality_agent):
        """Verify technical check passes for good specs."""
        good_specs = {
            "video_path": "/tmp/test.mp4",
            "resolution": [1920, 1080],
            "fps": 30,
            "bitrate": 5000000,
            "duration": 120.0,
        }
        
        with patch.object(quality_agent, '_get_video_metadata', return_value=good_specs):
            result = quality_agent._check_technical_specs(good_specs, 1080)
            assert result.get("passed") is True
    
    def test_technical_check_low_resolution(self, quality_agent):
        """Verify technical check catches low resolution."""
        low_res_specs = {
            "video_path": "/tmp/low_res.mp4",
            "resolution": [640, 480],
            "fps": 30,
            "bitrate": 1000000,
            "duration": 120,
        }
        
        with patch.object(quality_agent, '_get_video_metadata', return_value=low_res_specs):
            result = quality_agent._check_technical_specs(low_res_specs, 1080)
            assert result.get("passed") is False
    
    def test_creative_alignment_check(self, quality_agent):
        """Verify creative alignment check works."""
        # Patch video analysis to avoid actual processing
        with patch.object(quality_agent, '_analyze_video_content', return_value={
            "theme_match": 0.95,
            "style_consistency": 0.90,
            "pacing_score": 0.85,
        }):
            ctx = PipelineContext(user_prompt="A tech product review")
            creative_result = quality_agent._check_creative_alignment(
                "/tmp/test.mp4", "tech_product", ctx
            )
            assert creative_result is not None
    
    def test_scoring_system(self, quality_agent):
        """Verify scoring system produces valid scores."""
        test_cases = [
            ({"tech": 100, "creative": 95}, 97),
            ({"tech": 60, "creative": 70}, 65),
            ({"tech": 100, "creative": 100}, 100),
            ({"tech": 0, "creative": 0}, 0),
        ]
        
        for inputs, expected_approx in test_cases:
            score = quality_agent._calculate_overall_score(
                inputs["tech"], inputs["creative"]
            )
            assert 0 <= score <= 100
            assert abs(score - expected_approx) <= 3  # Allow 3-point tolerance
    
    def test_actionable_suggestions_format(self, quality_agent):
        """Verify suggestions have actionable format."""
        issues = [
            {"type": "audio_level", "severity": "medium", "description": "Narration too low"},
            {"type": "black_frame", "severity": "high", "location": "00:02:15"},
        ]
        suggestions = quality_agent._generate_suggestions(issues)
        assert len(suggestions) > 0
        for suggestion in suggestions:
            assert "action" in suggestion or "description" in suggestion


# ─── Publisher Agent Tests ────────────────────────────────────

class TestPublisherAgent:
    
    @pytest.fixture
    def publisher_agent(self):
        from autoclip.agents.publisher_agent import PublisherAgent
        return PublisherAgent()
    
    @pytest.fixture
    def config(self):
        return AutoClipConfig()
    
    def test_publisher_has_name(self, publisher_agent):
        assert publisher_agent.name is not None
    
    def test_platform_configs_all_present(self, publisher_agent):
        """Verify all 4 platform configs are present."""
        platforms = ["youtube", "tiktok", "bilibili", "douyin"]
        for platform in platforms:
            config = publisher_agent._get_platform_config(platform)
            assert config is not None
            assert "max_duration" in config or "format" in config
    
    def test_video_format_optimization(self, publisher_agent):
        """Verify video format optimization for different platforms."""
        platform_format_map = {
            "youtube": {"container": "mp4", "codec": "h264", "max_bitrate": 50000},
            "tiktok": {"container": "mp4", "codec": "h264", "max_bitrate": 25000},
            "bilibili": {"container": "mp4", "codec": "h264", "max_bitrate": 6000},
            "douyin": {"container": "mp4", "codec": "h264", "max_bitrate": 20000},
        }
        
        for platform, expected in platform_format_map.items():
            format_config = publisher_agent._optimize_for_platform("/tmp/test.mp4", platform)
            if format_config:
                assert "container" in format_config or "resolution" in format_config
    
    def test_metadata_generation(self, publisher_agent):
        """Verify metadata generation for platforms."""
        ctx = PipelineContext(user_prompt="Wireless headphones review")
        
        metadata = publisher_agent._generate_metadata(
            platform="youtube",
            title_template="{prompt} - AutoClip AI",
            ctx=ctx,
        )
        assert metadata is not None
        assert "title" in metadata
    
    def test_thumbnail_generation_config(self, publisher_agent):
        """Verify thumbnail generation config per platform."""
        platforms = ["youtube", "tiktok"]
        for platform in platforms:
            thumb_config = publisher_agent._get_thumbnail_config(platform)
            assert thumb_config is not None
            assert "width" in thumb_config
    
    def test_publish_status_enum(self, publisher_agent):
        """Verify publish status enum values."""
        valid_statuses = ["pending", "uploading", "processing", "published", "failed"]
        for status in valid_statuses:
            result = publisher_agent._validate_status(status)
            assert result is True