"""
AutoClip AI - Plugin Development Example
Demonstrates how to create a custom plugin for AutoClip AI.
"""

from autoclip.plugins import Plugin


class CustomTransitionPlugin(Plugin):
    """
    Custom plugin that adds unique video transition effects.
    
    This plugin demonstrates the plugin development workflow:
    1. Extend the Plugin base class
    2. Define actions via get_actions()
    3. Implement execute_action() for each action
    4. Register with PluginManager
    """
    
    def __init__(self):
        super().__init__()
        self.name = "custom_transitions"
        self.version = "1.0.0"
        self.description = "Adds custom cinematic transition effects"
        self.author = "Your Name"
        self.enabled = True
    
    def get_actions(self) -> list[dict]:
        """Define available actions for this plugin."""
        return [
            {
                "name": "glitch_transition",
                "description": "Apply a glitch-style transition between clips",
                "parameters": {
                    "intensity": {"type": "float", "default": 0.5, "min": 0.0, "max": 1.0},
                    "duration": {"type": "float", "default": 0.5, "min": 0.1, "max": 3.0},
                },
            },
            {
                "name": "light_leak_transition",
                "description": "Apply a light leak film transition",
                "parameters": {
                    "color": {"type": "str", "default": "warm", "options": ["warm", "cool", "neutral"]},
                    "intensity": {"type": "float", "default": 0.7, "min": 0.0, "max": 1.0},
                },
            },
            {
                "name": "smooth_zoom_transition",
                "description": "Apply a smooth zoom-in/out transition",
                "parameters": {
                    "direction": {"type": "str", "default": "in", "options": ["in", "out"]},
                    "speed": {"type": "float", "default": 1.0, "min": 0.5, "max": 3.0},
                },
            },
        ]
    
    def execute_action(self, action_name: str, **kwargs) -> dict:
        """
        Execute a plugin action.
        
        Args:
            action_name: Name of the action to execute
            **kwargs: Action-specific parameters
            
        Returns:
            Result dictionary with status and output
        """
        if action_name == "glitch_transition":
            return self._apply_glitch(**kwargs)
        elif action_name == "light_leak_transition":
            return self._apply_light_leak(**kwargs)
        elif action_name == "smooth_zoom_transition":
            return self._apply_smooth_zoom(**kwargs)
        else:
            return {"status": "error", "message": f"Unknown action: {action_name}"}
    
    def _apply_glitch(self, intensity: float = 0.5, duration: float = 0.5) -> dict:
        """Apply glitch transition effect."""
        # In production, this would use FFmpeg filters
        # ffmpeg -i input.mp4 -vf "glitch=intensity={intensity}:duration={duration}" output.mp4
        return {
            "status": "success",
            "effect": "glitch_transition",
            "parameters": {"intensity": intensity, "duration": duration},
            "ffmpeg_filter": f"glitch=intensity={intensity}:duration={duration}",
        }
    
    def _apply_light_leak(self, color: str = "warm", intensity: float = 0.7) -> dict:
        """Apply light leak transition effect."""
        color_map = {
            "warm": "orange",
            "cool": "blue",
            "neutral": "white",
        }
        return {
            "status": "success",
            "effect": "light_leak_transition",
            "parameters": {"color": color, "intensity": intensity},
            "overlay_color": color_map.get(color, "white"),
        }
    
    def _apply_smooth_zoom(self, direction: str = "in", speed: float = 1.0) -> dict:
        """Apply smooth zoom transition effect."""
        zoom_filter = "zoompan=z='min(zoom+0.0015,1.5)':d=1" if direction == "in" else \
                      "zoompan=z='max(zoom-0.0015,0.5)':d=1"
        return {
            "status": "success",
            "effect": "smooth_zoom_transition",
            "parameters": {"direction": direction, "speed": speed},
            "ffmpeg_filter": zoom_filter,
        }


# Usage example
if __name__ == "__main__":
    # Create plugin instance
    plugin = CustomTransitionPlugin()
    
    # List available actions
    print("Available actions:")
    for action in plugin.get_actions():
        print(f"  - {action['name']}: {action['description']}")
    
    # Execute an action
    result = plugin.execute_action("glitch_transition", intensity=0.8, duration=0.3)
    print(f"\nAction result: {result}")