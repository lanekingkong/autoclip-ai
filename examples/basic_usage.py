"""
AutoClip AI - Basic Usage Example
Demonstrates the simplest way to create a video with AutoClip AI.
"""

import asyncio
from autoclip.core.config import AutoClipConfig
from autoclip.core.orchestrator import AgentOrchestrator


async def main():
    """Create a simple product review video."""
    
    # Initialize configuration
    config = AutoClipConfig()
    config.ensure_directories()
    
    # Create orchestrator
    orchestrator = AgentOrchestrator(config)
    
    # Define your video concept
    prompt = """
    Create a 3-minute product review video for the latest wireless noise-canceling headphones.
    Cover: unboxing, design, sound quality test, noise cancellation demo, battery life, and final verdict.
    Style: tech review, professional but engaging.
    """
    
    # Run the full pipeline
    result = await orchestrator.orchestrate_pipeline(
        user_prompt=prompt,
        style="tech_product",
        platforms=["youtube", "tiktok"],
        duration_minutes=3.0,
        aspect_ratio="16:9",
    )
    
    # Print results
    print(f"Task ID: {result['task_id']}")
    print(f"Success: {result['success']}")
    print(f"Final Video: {result.get('final_video_path', 'N/A')}")
    
    if result.get("publishing_results"):
        for platform, info in result["publishing_results"].items():
            print(f"  {platform}: {info.get('status', 'unknown')}")


if __name__ == "__main__":
    asyncio.run(main())