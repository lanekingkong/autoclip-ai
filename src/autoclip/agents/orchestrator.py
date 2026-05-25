"""
AutoClip AI - Agent Orchestrator
Central coordinator for the multi-agent video production system.
Inspired by CutClaw's multi-agent pipeline and AgentCut's 6-agent architecture.
"""

from typing import Any
from loguru import logger

from autoclip.core.config import AutoClipConfig
from autoclip.agents.director import DirectorAgent
from autoclip.agents.script_agent import ScriptAgent
from autoclip.agents.material_agent import MaterialAgent
from autoclip.agents.editor_agent import EditorAgent
from autoclip.agents.publisher_agent import PublisherAgent
from autoclip.agents.quality_agent import QualityAgent


class AgentOrchestrator:
    """
    Orchestrates all AI agents in the video production pipeline.
    
    Agent Collaboration Model:
    1. DirectorAgent - Analyzes creative vision, plans overall strategy
    2. ScriptAgent - Writes production script with scene descriptions
    3. MaterialAgent - Searches/collects/generates visual and audio assets
    4. EditorAgent - Executes video editing, transitions, effects
    5. QualityAgent - Validates final output quality
    6. PublisherAgent - Handles multi-platform publishing
    
    Parallel execution where possible (Material collection runs in parallel).
    """
    
    def __init__(self, config: AutoClipConfig):
        self.config = config
        self.director = DirectorAgent(config)
        self.script_writer = ScriptAgent(config)
        self.material_collector = MaterialAgent(config)
        self.editor = EditorAgent(config)
        self.quality_checker = QualityAgent(config)
        self.publisher = PublisherAgent(config)
        
        logger.info("AgentOrchestrator initialized with 6 specialized agents")
    
    async def run_topic_selection(self, context) -> dict:
        """Stage 1: Topic Selection & Creative Direction."""
        logger.info(f"[Stage 1] Topic selection: {context.user_prompt}")
        
        result = await self.director.analyze(
            user_prompt=context.user_prompt,
            style=context.style,
            platforms=context.target_platforms,
            duration=context.duration_minutes
        )
        return result
    
    async def run_script_writing(self, context) -> dict:
        """Stage 2: Script Writing & Scene Planning."""
        logger.info("[Stage 2] Script writing")
        
        result = await self.script_writer.write(
            topic_analysis=context.topic_analysis,
            style=context.style,
            duration=context.duration_minutes
        )
        return result
    
    async def run_material_collection(self, context) -> dict:
        """Stage 3: Material Collection (Visual + Audio in parallel)."""
        logger.info("[Stage 3] Material collection")
        
        result = await self.material_collector.collect(
            script=context.script,
            topic_analysis=context.topic_analysis
        )
        return result
    
    async def run_video_editing(self, context) -> str:
        """Stage 4: Video Editing & Composition."""
        logger.info("[Stage 4] Video editing")
        
        result = await self.editor.edit(
            script=context.script,
            materials=context.material_list,
            config={
                "aspect_ratio": context.aspect_ratio,
                "fps": self.config.video.default_fps,
                "resolution": self.config.video.default_resolution,
            }
        )
        return result
    
    async def run_quality_check(self, context) -> dict:
        """Stage 5: Quality Assurance."""
        logger.info("[Stage 5] Quality check")
        
        result = await self.quality_checker.check(
            video_path=context.edited_video_path,
            script=context.script,
            requirements=context.topic_analysis
        )
        return result
    
    async def run_publishing(self, context) -> dict:
        """Stage 6: Multi-platform Publishing."""
        logger.info("[Stage 6] Publishing")
        
        result = await self.publisher.publish(
            video_path=context.edited_video_path,
            script=context.script,
            platforms=context.target_platforms,
            quality_report=context.quality_report
        )
        return result