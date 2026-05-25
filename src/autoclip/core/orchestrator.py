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
    
    Design Principles:
    - Each agent is independently replaceable
    - Agents communicate through structured context objects
    - Parallel execution where possible
    - Graceful degradation on partial failures
    - Full observability with detailed logging
    """
    
    def __init__(self, config: AutoClipConfig):
        self.config = config
        self.agents = {
            "director": DirectorAgent(),
            "script": ScriptAgent(),
            "material": MaterialAgent(),
            "editor": EditorAgent(),
            "quality": QualityAgent(),
            "publisher": PublisherAgent(),
        }
        logger.info(f"Initialized AgentOrchestrator with {len(self.agents)} agents")
    
    async def orchestrate_pipeline(self, user_prompt: str, **kwargs) -> dict[str, Any]:
        """
        Execute the full video production pipeline.
        
        Args:
            user_prompt: User's video concept/description
            **kwargs: Additional parameters (style, platforms, duration, etc.)
            
        Returns:
            Dictionary with pipeline results and metadata
        """
        logger.info(f"Starting pipeline for prompt: {user_prompt[:100]}...")
        
        # Initialize pipeline context
        from autoclip.core.pipeline import PipelineContext
        ctx = PipelineContext(user_prompt=user_prompt, **kwargs)
        
        results = {
            "task_id": ctx.task_id,
            "user_prompt": user_prompt,
            "stages": {},
            "final_video_path": None,
            "publishing_results": {},
            "errors": [],
            "warnings": [],
        }
        
        try:
            # Stage 1: Director Agent - Creative Vision
            logger.info("Stage 1: Director Agent analyzing creative vision...")
            director_output = await self.agents["director"].analyze(ctx, self.config)
            results["stages"]["director"] = director_output
            ctx.update_from_director(director_output)
            
            # Stage 2: Script Agent - Production Script
            logger.info("Stage 2: Script Agent generating production script...")
            script_output = await self.agents["script"].generate_script(ctx, director_output, self.config)
            results["stages"]["script"] = script_output
            
            # Stage 3: Material Agent - Asset Collection
            logger.info("Stage 3: Material Agent collecting assets...")
            material_output = await self.agents["material"].collect_materials(script_output, self.config)
            results["stages"]["material"] = material_output
            
            # Stage 4: Editor Agent - Video Editing
            logger.info("Stage 4: Editor Agent editing video...")
            editor_output = await self.agents["editor"].edit_video(
                script_output, material_output, self.config
            )
            results["stages"]["editor"] = editor_output
            results["final_video_path"] = editor_output.get("video_path")
            
            # Stage 5: Quality Agent - Validation
            logger.info("Stage 5: Quality Agent validating output...")
            quality_output = await self.agents["quality"].validate(
                editor_output, ctx, self.config
            )
            results["stages"]["quality"] = quality_output
            
            # Stage 6: Publisher Agent - Multi-platform Publishing
            if quality_output.get("passed", False):
                logger.info("Stage 6: Publisher Agent publishing to platforms...")
                publish_output = await self.agents["publisher"].publish(
                    editor_output, ctx, self.config
                )
                results["stages"]["publisher"] = publish_output
                results["publishing_results"] = publish_output
            else:
                logger.warning("Quality check failed, skipping publishing")
                results["warnings"].append("Quality check failed, publishing skipped")
            
            logger.success(f"Pipeline completed successfully: {ctx.task_id}")
            results["success"] = True
            
        except Exception as e:
            logger.error(f"Pipeline failed: {e}")
            results["success"] = False
            results["errors"].append(str(e))
        
        return results
    
    def get_agent_status(self) -> dict[str, dict]:
        """
        Get status of all agents.
        
        Returns:
            Dictionary with agent name -> status info
        """
        status = {}
        for name, agent in self.agents.items():
            status[name] = {
                "name": agent.name,
                "ready": True,  # Could be more sophisticated
                "last_activity": None,  # Could track
                "capabilities": getattr(agent, "capabilities", []),
            }
        return status
    
    async def execute_agent_action(
        self,
        agent_name: str,
        action: str,
        **kwargs,
    ) -> Any:
        """
        Execute a specific action on a specific agent.
        
        Args:
            agent_name: Name of the agent (director, script, material, editor, quality, publisher)
            action: Action to execute (method name)
            **kwargs: Arguments for the action
            
        Returns:
            Result of the agent action
        """
        if agent_name not in self.agents:
            raise ValueError(f"Unknown agent: {agent_name}")
        
        agent = self.agents[agent_name]
        if not hasattr(agent, action):
            raise ValueError(f"Agent {agent_name} has no action '{action}'")
        
        method = getattr(agent, action)
        return await method(**kwargs)
    
    def get_agent_capabilities(self) -> dict[str, list[str]]:
        """
        Get capabilities of all agents.
        
        Returns:
            Dictionary with agent name -> list of capabilities
        """
        capabilities = {}
        for name, agent in self.agents.items():
            # Try to get capabilities from agent, otherwise infer
            if hasattr(agent, "get_capabilities"):
                caps = agent.get_capabilities()
            else:
                caps = [m for m in dir(agent) if not m.startswith("_")]
            capabilities[name] = caps
        return capabilities