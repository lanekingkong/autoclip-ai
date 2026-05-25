"""
AutoClip AI - Command Line Interface
For users who prefer terminal-based video production.
"""

import asyncio
import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeRemainingColumn
from rich.table import Table
from rich.markdown import Markdown
from rich.live import Live

from autoclip.core.config import config, AutoClipConfig
from autoclip.core.pipeline import VideoPipeline, PipelineContext, PipelineCallback, PipelineStage

app = typer.Typer(
    name="autoclip",
    help="AutoClip AI - Multi-Agent Video Production Pipeline",
    add_completion=False,
)

console = Console()


@app.command()
def create(
    prompt: str = typer.Argument(..., help="Video description or creative prompt"),
    style: str = typer.Option("auto", "-s", "--style", help="Style preset (auto, tech_product, travel_vlog, social_media_ad, explainer, brand_story)"),
    platforms: str = typer.Option("youtube", "-p", "--platform", help="Target platform(s), comma-separated"),
    duration: Optional[float] = typer.Option(None, "-d", "--duration", help="Target duration in minutes"),
    aspect_ratio: str = typer.Option("16:9", "-a", "--aspect", help="Video aspect ratio"),
    output: Optional[str] = typer.Option(None, "-o", "--output", help="Custom output path"),
):
    """
    Create a video from a text prompt using multi-agent AI pipeline.
    
    Example:
        autoclip create "Tech product review video" --style tech_product --platform youtube,tiktok
    """
    platforms_list = [p.strip() for p in platforms.split(",")]
    
    console.print(Panel.fit(
        f"[bold cyan]AutoClip AI[/bold cyan]\nCreating: [yellow]{prompt}[/yellow]",
        border_style="cyan"
    ))
    
    context = PipelineContext(
        user_prompt=prompt,
        style=style,
        target_platforms=platforms_list,
        duration_minutes=duration,
        aspect_ratio=aspect_ratio,
    )
    
    if output:
        config.output_dir = output
    
    # Set up progress callback
    callback = _create_progress_callback()
    
    pipeline = VideoPipeline(config, callback)
    
    async def run_pipeline():
        result = await pipeline.run(context)
        
        if result.errors:
            console.print(f"\n[red]Pipeline failed:[/red]")
            for error in result.errors:
                console.print(f"  • {error}")
            return
        
        console.print(f"\n[green]Video created successfully![/green]")
        if result.edited_video_path:
            console.print(f"  Output: [bold]{result.edited_video_path}[/bold]")
        
        # Show stage summary
        table = Table(title="Pipeline Stages")
        table.add_column("Stage", style="cyan")
        table.add_column("Status", style="green")
        table.add_column("Duration")
        
        for entry in result.stage_history:
            status = entry.get("status", "unknown")
            elapsed = entry.get("elapsed_seconds", 0)
            table.add_row(
                entry.get("stage", ""),
                status,
                f"{elapsed:.1f}s" if elapsed else "-"
            )
        
        console.print(table)
    
    asyncio.run(run_pipeline())


@app.command()
def plugins():
    """List all installed plugins."""
    from autoclip.plugins import PluginManager
    
    manager = PluginManager(config)
    plugins = manager.get_all_plugins()
    
    if not plugins:
        console.print("[yellow]No plugins installed.[/yellow]")
        return
    
    table = Table(title="Installed Plugins")
    table.add_column("Name", style="cyan")
    table.add_column("Version")
    table.add_column("Status")
    table.add_column("Actions")
    
    for p in plugins:
        table.add_row(
            p.name,
            p.version,
            "[green]enabled[/green]" if p.enabled else "[red]disabled[/red]",
            str(len(p.get_actions())),
        )
    
    console.print(table)


@app.command()
def init(workspace: str = typer.Option("./autoclip_workspace", "-w", "--workspace")):
    """Initialize a new AutoClip workspace."""
    ws_path = Path(workspace)
    ws_path.mkdir(parents=True, exist_ok=True)
    
    dirs = ["input", "output", "cache", "plugins", "templates"]
    for d in dirs:
        (ws_path / d).mkdir(exist_ok=True)
    
    console.print(f"[green]Workspace initialized at:[/green] {ws_path.absolute()}")
    console.print("Created directories: input, output, cache, plugins, templates")


@app.command()
def info():
    """Show system information and configuration."""
    table = Table(title="AutoClip AI Configuration")
    table.add_column("Setting", style="cyan")
    table.add_column("Value")
    
    table.add_row("Version", config.version)
    table.add_row("LLM Provider", config.llm.provider)
    table.add_row("LLM Model", config.llm.model)
    table.add_row("Debug Mode", str(config.debug))
    table.add_row("Max Concurrent Jobs", str(config.pipeline.max_concurrent_jobs))
    table.add_row("Output Directory", config.output_dir)
    table.add_row("Cache Directory", config.pipeline.cache_dir)
    
    console.print(table)


def _create_progress_callback() -> PipelineCallback:
    """Create a callback handler with rich progress bars."""
    callback = PipelineCallback()
    
    def on_stage_start(stage: PipelineStage, ctx):
        console.print(f"  [{stage.value}] Starting...")
    
    def on_stage_complete(stage: PipelineStage, ctx, result):
        console.print(f"  [{stage.value}] [green]Completed[/green]")
    
    def on_stage_error(stage: PipelineStage, ctx, error):
        console.print(f"  [{stage.value}] [red]Error: {error}[/red]")
    
    callback.on_stage_start = on_stage_start
    callback.on_stage_complete = on_stage_complete
    callback.on_stage_error = on_stage_error
    
    return callback


def main():
    """Entry point for autoclip CLI."""
    app()


if __name__ == "__main__":
    main()