"""
AutoClip AI - Advanced Usage Example
Demonstrates custom agent configuration, plugin usage, and multi-platform publishing.
"""

import asyncio
from autoclip.core.config import AutoClipConfig
from autoclip.core.orchestrator import AgentOrchestrator
from autoclip.plugins import PluginManager


async def main():
    """Advanced video production with custom plugins and multi-platform output."""
    
    # Custom configuration
    config = AutoClipConfig()
    config.llm.provider = "openai"
    config.llm.model = "gpt-4o"
    config.llm.temperature = 0.8  # More creative
    config.video.default_fps = 60
    config.video.default_resolution = (3840, 2160)  # 4K
    config.pipeline.max_concurrent_jobs = 8
    config.ensure_directories()
    
    # Initialize plugin system
    plugin_manager = PluginManager(config)
    plugin_manager.discover_plugins()
    
    # Enable specific plugins
    plugin_manager.enable_plugin("stock_footage")
    plugin_manager.enable_plugin("premiere_pro")
    
    print(f"Enabled plugins: {plugin_manager.get_enabled_plugins()}")
    
    # Create orchestrator
    orchestrator = AgentOrchestrator(config)
    
    # Check agent status
    agent_status = orchestrator.get_agent_status()
    print("\nAgent Status:")
    for name, status in agent_status.items():
        print(f"  {name}: {status['name']} (ready: {status['ready']})")
    
    # Complex video concept
    prompt = """
    Create a cinematic travel vlog about Tokyo, Japan.
    Include: morning at Tsukiji Market, afternoon at Shibuya Crossing,
    evening at Shinjuku, and night at Akihabara.
    Style: cinematic travel vlog with Japanese lo-fi background music.
    Duration: 8 minutes.
    """
    
    # Run pipeline with all options
    result = await orchestrator.orchestrate_pipeline(
        user_prompt=prompt,
        style="travel_vlog",
        platforms=["youtube", "bilibili", "tiktok", "douyin"],
        duration_minutes=8.0,
        aspect_ratio="16:9",
        language="bilingual",  # Chinese + English subtitles
        music_style="japanese_lo_fi",
        color_grading="cinematic_warm",
    )
    
    # Detailed results
    print(f"\n{'='*50}")
    print(f"Task ID: {result['task_id']}")
    print(f"Success: {result['success']}")
    print(f"Final Video: {result.get('final_video_path', 'N/A')}")
    
    print("\nStage Results:")
    for stage, output in result.get("stages", {}).items():
        print(f"  {stage}: completed")
    
    print("\nPublishing Results:")
    for platform, info in result.get("publishing_results", {}).items():
        status = info.get("status", "unknown")
        url = info.get("url", "N/A")
        print(f"  {platform}: {status} -> {url}")
    
    if result.get("errors"):
        print(f"\nErrors: {result['errors']}")
    if result.get("warnings"):
        print(f"\nWarnings: {result['warnings']}")


if __name__ == "__main__":
    asyncio.run(main())