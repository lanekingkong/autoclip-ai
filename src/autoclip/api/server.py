"""
AutoClip AI - FastAPI Server
Provides REST API and WebSocket endpoints for the video production pipeline.
"""

import asyncio
import uuid
from typing import Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from autoclip.core.config import config
from autoclip.core.pipeline import VideoPipeline, PipelineContext, PipelineStage, PipelineCallback
from autoclip.plugins import PluginManager

app = FastAPI(
    title="AutoClip AI",
    description="Multi-Agent AI Video Production Pipeline API",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize pipeline and plugins
plugin_manager = PluginManager(config)
active_connections: dict[str, WebSocket] = {}


# ─── Pydantic Models ───────────────────────────────────────────

class VideoRequest(BaseModel):
    prompt: str = Field(..., description="Video description or creative prompt")
    style: str = Field(default="auto", description="Style preset: auto, tech_product, travel_vlog, social_media_ad, explainer, brand_story")
    platforms: list[str] = Field(default=["youtube"], description="Target platforms: youtube, tiktok, bilibili, douyin")
    duration: Optional[float] = Field(default=None, description="Target duration in minutes")
    aspect_ratio: str = Field(default="16:9", description="Video aspect ratio")


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    current_stage: Optional[str] = None
    progress: float = 0.0
    error: Optional[str] = None


# ─── REST Endpoints ────────────────────────────────────────────

@app.get("/")
async def root():
    return {"name": "AutoClip AI", "version": "1.0.0", "status": "running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/api/videos/create")
async def create_video(request: VideoRequest, background_tasks: BackgroundTasks):
    """Create a new video production task."""
    context = PipelineContext(
        task_id=str(uuid.uuid4())[:8],
        user_prompt=request.prompt,
        style=request.style,
        target_platforms=request.platforms,
        duration_minutes=request.duration,
        aspect_ratio=request.aspect_ratio,
    )
    
    pipeline = VideoPipeline(config)
    background_tasks.add_task(pipeline.run, context)
    
    return {"task_id": context.task_id, "status": "pending"}


@app.get("/api/tasks/{task_id}")
async def get_task_status(task_id: str):
    """Get status of a specific task."""
    # In production, would query from task database
    return {"task_id": task_id, "status": "unknown"}


@app.get("/api/videos/{video_id}")
async def get_video(video_id: str):
    """Download rendered video."""
    video_path = config.output_dir / f"{video_id}.mp4"
    path_str = str(video_path)
    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    return FileResponse(path=path_str, media_type="video/mp4")


# ─── Plugin Endpoints ──────────────────────────────────────────

@app.get("/api/plugins")
async def list_plugins():
    """List all installed plugins."""
    plugins = plugin_manager.get_all_plugins()
    return {
        "total": len(plugins),
        "plugins": [
            {
                "name": p.name,
                "version": p.version,
                "enabled": p.enabled,
                "actions_count": len(p.get_actions()),
            }
            for p in plugins
        ],
    }


@app.post("/api/plugins/{plugin_name}/actions/{action_name}")
async def execute_plugin_action(plugin_name: str, action_name: str, params: dict = {}):
    """Execute a plugin action."""
    try:
        result = plugin_manager.execute_plugin_action(plugin_name, action_name, **params)
        return {"success": True, "result": result}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── Config Endpoints ──────────────────────────────────────────

@app.get("/api/config")
async def get_config():
    """Get current configuration."""
    return {
        "version": config.version,
        "debug": config.debug,
        "llm_provider": config.llm.provider,
        "llm_model": config.llm.model,
        "pipeline_max_jobs": config.pipeline.max_concurrent_jobs,
        "supported_platforms": list(PublisherAgent.PLATFORM_CONFIGS.keys()) if hasattr(PublisherAgent, 'PLATFORM_CONFIGS') else [],
    }


# ─── WebSocket Endpoint ────────────────────────────────────────

@app.websocket("/ws/{task_id}")
async def websocket_endpoint(websocket: WebSocket, task_id: str):
    """WebSocket for real-time pipeline progress updates."""
    await websocket.accept()
    active_connections[task_id] = websocket
    
    try:
        while True:
            data = await websocket.receive_json()
            # Handle messages from client
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
            elif data.get("type") == "cancel":
                await websocket.send_json({"type": "cancelled", "task_id": task_id})
                break
    except WebSocketDisconnect:
        pass
    finally:
        active_connections.pop(task_id, None)


# ─── Static Files ──────────────────────────────────────────────

# Mount frontend static files (if frontend is built)
try:
    app.mount("/ui", StaticFiles(directory="../frontend", html=True), name="frontend")
except Exception:
    pass


# ─── Startup ───────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    config.ensure_directories()
    print(f"AutoClip AI Server v{config.version} started")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=config.debug)