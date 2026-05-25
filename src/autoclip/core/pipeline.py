"""
AutoClip AI - Core Pipeline Engine
Orchestrates the end-to-end video production pipeline with multi-agent collaboration.
"""

import asyncio
import time
import uuid
from enum import Enum
from dataclasses import dataclass, field
from typing import Any, Optional, Callable
from pathlib import Path
from datetime import datetime

from loguru import logger


class PipelineStage(str, Enum):
    """Stages of the video production pipeline."""
    INIT = "init"
    TOPIC_SELECTION = "topic_selection"
    SCRIPT_WRITING = "script_writing"
    MATERIAL_COLLECTION = "material_collection"
    VIDEO_EDITING = "video_editing"
    QUALITY_CHECK = "quality_check"
    PUBLISHING = "publishing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskStatus(str, Enum):
    """Status of a pipeline task."""
    PENDING = "pending"
    RUNNING = "running"
    WAITING_INPUT = "waiting_input"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class PipelineContext:
    """Context passed between pipeline stages."""
    task_id: str
    user_prompt: str
    style: str = "auto"
    target_platforms: list[str] = field(default_factory=list)
    duration_minutes: Optional[float] = None
    aspect_ratio: str = "16:9"
    
    # Stage outputs
    topic_analysis: Optional[dict] = None
    script: Optional[dict] = None
    material_list: Optional[list] = None
    edited_video_path: Optional[str] = None
    quality_report: Optional[dict] = None
    publish_results: Optional[dict] = None
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    errors: list[str] = field(default_factory=list)
    stage_history: list[dict] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "user_prompt": self.user_prompt,
            "style": self.style,
            "target_platforms": self.target_platforms,
            "duration_minutes": self.duration_minutes,
            "aspect_ratio": self.aspect_ratio,
            "stage_outputs": {
                "topic_analysis": self.topic_analysis,
                "script": self.script,
                "material_list": self.material_list,
                "edited_video_path": self.edited_video_path,
                "quality_report": self.quality_report,
                "publish_results": self.publish_results,
            },
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


class PipelineCallback:
    """Callback handler for pipeline events."""
    
    def __init__(self):
        self.on_stage_start: Optional[Callable] = None
        self.on_stage_complete: Optional[Callable] = None
        self.on_stage_error: Optional[Callable] = None
        self.on_progress: Optional[Callable] = None
        self.on_checkpoint: Optional[Callable] = None
        self.on_user_input_required: Optional[Callable] = None


class VideoPipeline:
    """
    Core pipeline orchestrator for AutoClip AI.
    
    Manages the full lifecycle: Topic Selection → Script Writing → 
    Material Collection → Video Editing → Quality Check → Publishing.
    """
    
    STAGE_ORDER = [
        PipelineStage.INIT,
        PipelineStage.TOPIC_SELECTION,
        PipelineStage.SCRIPT_WRITING,
        PipelineStage.MATERIAL_COLLECTION,
        PipelineStage.VIDEO_EDITING,
        PipelineStage.QUALITY_CHECK,
        PipelineStage.PUBLISHING,
    ]
    
    def __init__(self, config, callback: Optional[PipelineCallback] = None):
        self.config = config
        self.callback = callback or PipelineCallback()
        self._active_tasks: dict[str, PipelineContext] = {}
        self._stage_handlers: dict[PipelineStage, Callable] = {}
        self._setup_default_handlers()
    
    def _setup_default_handlers(self):
        """Register default stage handlers."""
        from autoclip.agents.orchestrator import AgentOrchestrator
        orchestrator = AgentOrchestrator(self.config)
        
        self._stage_handlers = {
            PipelineStage.TOPIC_SELECTION: orchestrator.run_topic_selection,
            PipelineStage.SCRIPT_WRITING: orchestrator.run_script_writing,
            PipelineStage.MATERIAL_COLLECTION: orchestrator.run_material_collection,
            PipelineStage.VIDEO_EDITING: orchestrator.run_video_editing,
            PipelineStage.QUALITY_CHECK: orchestrator.run_quality_check,
            PipelineStage.PUBLISHING: orchestrator.run_publishing,
        }
    
    def register_stage_handler(self, stage: PipelineStage, handler: Callable):
        """Register a custom handler for a pipeline stage."""
        self._stage_handlers[stage] = handler
    
    async def run(self, context: PipelineContext) -> PipelineContext:
        """
        Execute the full pipeline for a given context.
        
        Args:
            context: Pipeline context with user prompt and parameters.
            
        Returns:
            Updated PipelineContext with all stage outputs.
        """
        context.task_id = context.task_id or str(uuid.uuid4())[:8]
        self._active_tasks[context.task_id] = context
        
        logger.info(f"Pipeline started: {context.task_id} - '{context.user_prompt[:50]}...'")
        
        try:
            for stage in self.STAGE_ORDER:
                if stage == PipelineStage.INIT:
                    continue
                
                await self._execute_stage(stage, context)
                
                if context.errors and stage != PipelineStage.PUBLISHING:
                    logger.error(f"Pipeline failed at {stage}: {context.errors[-1]}")
                    context.stage_history.append({
                        "stage": PipelineStage.FAILED.value,
                        "error": context.errors[-1],
                        "timestamp": datetime.now().isoformat()
                    })
                    return context
                
            context.stage_history.append({
                "stage": PipelineStage.COMPLETED.value,
                "timestamp": datetime.now().isoformat()
            })
            logger.info(f"Pipeline completed: {context.task_id}")
            
        except Exception as e:
            logger.exception(f"Pipeline error: {e}")
            context.errors.append(str(e))
        
        finally:
            self._active_tasks.pop(context.task_id, None)
        
        return context
    
    async def _execute_stage(self, stage: PipelineStage, context: PipelineContext):
        """Execute a single pipeline stage."""
        start_time = time.time()
        context.stage_history.append({
            "stage": stage.value,
            "status": "started",
            "timestamp": datetime.now().isoformat()
        })
        
        # Trigger callback
        if self.callback.on_stage_start:
            self.callback.on_stage_start(stage, context)
        
        try:
            handler = self._stage_handlers.get(stage)
            if handler:
                result = await handler(context)
                self._apply_stage_result(stage, context, result)
            else:
                logger.warning(f"No handler registered for stage: {stage}")
            
            elapsed = time.time() - start_time
            context.stage_history[-1].update({
                "status": "completed",
                "elapsed_seconds": round(elapsed, 2)
            })
            
            if self.callback.on_stage_complete:
                self.callback.on_stage_complete(stage, context, result)
                
        except Exception as e:
            elapsed = time.time() - start_time
            context.stage_history[-1].update({
                "status": "failed",
                "error": str(e),
                "elapsed_seconds": round(elapsed, 2)
            })
            context.errors.append(f"[{stage.value}] {str(e)}")
            
            if self.callback.on_stage_error:
                self.callback.on_stage_error(stage, context, e)
    
    def _apply_stage_result(self, stage: PipelineStage, context: PipelineContext, result: Any):
        """Apply stage output to context."""
        mapping = {
            PipelineStage.TOPIC_SELECTION: "topic_analysis",
            PipelineStage.SCRIPT_WRITING: "script",
            PipelineStage.MATERIAL_COLLECTION: "material_list",
            PipelineStage.VIDEO_EDITING: "edited_video_path",
            PipelineStage.QUALITY_CHECK: "quality_report",
            PipelineStage.PUBLISHING: "publish_results",
        }
        
        attr = mapping.get(stage)
        if attr:
            setattr(context, attr, result)
        
        context.updated_at = datetime.now().isoformat()
    
    async def resume_from_checkpoint(self, task_id: str) -> Optional[PipelineContext]:
        """Resume a pipeline from its last checkpoint."""
        checkpoint_path = Path(self.config.pipeline.checkpoint_dir) / f"{task_id}.json"
        if not checkpoint_path.exists():
            return None
        
        import json
        with open(checkpoint_path, "r") as f:
            data = json.load(f)
        
        context = PipelineContext(**data)
        last_completed = None
        
        for entry in context.stage_history:
            if entry.get("status") == "completed":
                last_completed = PipelineStage(entry["stage"])
        
        if last_completed:
            resume_from = self.STAGE_ORDER[self.STAGE_ORDER.index(last_completed) + 1]
            logger.info(f"Resuming {task_id} from stage: {resume_from}")
            return await self.run(context)
        
        return None
    
    def get_active_tasks(self) -> list[dict]:
        """Get all currently active tasks."""
        return [
            {"task_id": tid, "stage": ctx.stage_history[-1]["stage"] if ctx.stage_history else "init"}
            for tid, ctx in self._active_tasks.items()
        ]
    
    def cancel_task(self, task_id: str) -> bool:
        """Cancel a running task."""
        if task_id in self._active_tasks:
            ctx = self._active_tasks[task_id]
            ctx.stage_history.append({
                "stage": PipelineStage.CANCELLED.value,
                "timestamp": datetime.now().isoformat()
            })
            self._active_tasks.pop(task_id, None)
            return True
        return False