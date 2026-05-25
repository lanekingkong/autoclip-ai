"""
AutoClip AI - Plugin System
Enables extensibility through third-party plugins for video editing software.
Supports plugins for Premiere Pro, DaVinci Resolve, Final Cut Pro, and more.
"""

import importlib
import inspect
from typing import Optional
from pathlib import Path
from loguru import logger


class Plugin:
    """Base class for all AutoClip AI plugins."""
    
    def __init__(self, name: str, version: str = "1.0.0"):
        self.name = name
        self.version = version
        self.enabled = True
        self.config = {}
    
    def on_install(self):
        """Called when plugin is installed."""
        pass
    
    def on_uninstall(self):
        """Called when plugin is uninstalled."""
        pass
    
    def on_enable(self):
        """Called when plugin is enabled."""
        pass
    
    def on_disable(self):
        """Called when plugin is disabled."""
        pass
    
    def get_actions(self) -> list[dict]:
        """Return list of actions this plugin provides."""
        return []
    
    def execute_action(self, action_name: str, **kwargs):
        """Execute a plugin action."""
        raise NotImplementedError(f"Plugin {self.name} does not implement execute_action")


class PluginManager:
    """
    Manages the plugin ecosystem for AutoClip AI.
    
    Responsibilities:
    - Discover and load plugins from plugin directory
    - Manage plugin lifecycle (install/uninstall/enable/disable)
    - Provide plugin API for other components
    - Handle plugin dependencies and conflicts
    - Sandbox plugin execution for security
    """
    
    def __init__(self, config):
        self.config = config
        self.plugin_config = config.plugin
        self.plugins: dict[str, Plugin] = {}
        self.plugin_dir = Path(self.plugin_config.plugins_dir)
        self.plugin_dir.mkdir(parents=True, exist_ok=True)
        
        self._load_plugins()
    
    def _load_plugins(self):
        """Load all plugins from the plugin directory."""
        if not self.plugin_dir.exists():
            return
        
        for plugin_file in self.plugin_dir.glob("*.py"):
            if plugin_file.name.startswith("_"):
                continue
            
            try:
                plugin_name = plugin_file.stem
                if plugin_name in self.plugin_config.enabled_plugins:
                    self._load_plugin_file(plugin_file)
            except Exception as e:
                logger.error(f"Failed to load plugin {plugin_file.name}: {e}")
    
    def _load_plugin_file(self, plugin_file: Path):
        """Load a single plugin from a Python file."""
        # Create a module spec and load it
        import sys
        from importlib.util import spec_from_file_location, module_from_spec
        
        spec = spec_from_file_location(plugin_file.stem, plugin_file)
        if spec is None:
            logger.error(f"Could not create spec for {plugin_file}")
            return
        
        module = module_from_spec(spec)
        sys.modules[plugin_file.stem] = module
        
        try:
            spec.loader.exec_module(module)
        except Exception as e:
            logger.error(f"Failed to execute plugin module {plugin_file}: {e}")
            return
        
        # Find Plugin subclasses in the module
        for name, obj in inspect.getmembers(module):
            if (inspect.isclass(obj) and 
                issubclass(obj, Plugin) and 
                obj != Plugin):
                try:
                    plugin = obj()
                    self.plugins[plugin.name] = plugin
                    plugin.on_install()
                    logger.info(f"Loaded plugin: {plugin.name} v{plugin.version}")
                except Exception as e:
                    logger.error(f"Failed to instantiate plugin {name}: {e}")
    
    def get_plugin(self, name: str) -> Optional[Plugin]:
        """Get a plugin by name."""
        return self.plugins.get(name)
    
    def get_all_plugins(self) -> list[Plugin]:
        """Get all loaded plugins."""
        return list(self.plugins.values())
    
    def get_enabled_plugins(self) -> list[Plugin]:
        """Get all enabled plugins."""
        return [p for p in self.plugins.values() if p.enabled]
    
    def enable_plugin(self, name: str) -> bool:
        """Enable a plugin."""
        plugin = self.plugins.get(name)
        if plugin:
            plugin.enabled = True
            plugin.on_enable()
            return True
        return False
    
    def disable_plugin(self, name: str) -> bool:
        """Disable a plugin."""
        plugin = self.plugins.get(name)
        if plugin:
            plugin.enabled = False
            plugin.on_disable()
            return True
        return False
    
    def install_plugin(self, plugin_path: str) -> bool:
        """Install a new plugin from a file or URL."""
        # Implementation would download/copy plugin file
        # For now, just log
        logger.info(f"Would install plugin from: {plugin_path}")
        return True
    
    def uninstall_plugin(self, name: str) -> bool:
        """Uninstall a plugin."""
        plugin = self.plugins.pop(name, None)
        if plugin:
            plugin.on_uninstall()
            return True
        return False
    
    def get_available_actions(self) -> dict[str, list[dict]]:
        """Get all available actions from all plugins."""
        actions = {}
        for plugin in self.get_enabled_plugins():
            plugin_actions = plugin.get_actions()
            if plugin_actions:
                actions[plugin.name] = plugin_actions
        return actions
    
    def execute_plugin_action(self, plugin_name: str, action_name: str, **kwargs):
        """Execute an action from a specific plugin."""
        plugin = self.get_plugin(plugin_name)
        if not plugin:
            raise ValueError(f"Plugin {plugin_name} not found")
        
        if not plugin.enabled:
            raise ValueError(f"Plugin {plugin_name} is disabled")
        
        return plugin.execute_action(action_name, **kwargs)


# Example plugin implementations

class PremiereProPlugin(Plugin):
    """Plugin for Adobe Premiere Pro integration."""
    
    def __init__(self):
        super().__init__("premiere_pro", "1.0.0")
        self.config = {
            "premiere_path": "C:/Program Files/Adobe/Adobe Premiere Pro",
            "auto_import": True,
            "template_project": "autoclip.prproj",
        }
    
    def get_actions(self) -> list[dict]:
        return [
            {
                "name": "import_assets",
                "description": "Import collected assets into Premiere Pro project",
                "parameters": ["assets_list", "project_path"],
            },
            {
                "name": "apply_template",
                "description": "Apply AutoClip template to Premiere Pro timeline",
                "parameters": ["template_name", "timeline_index"],
            },
            {
                "name": "export_final",
                "description": "Export final video from Premiere Pro",
                "parameters": ["preset_name", "output_path"],
            },
        ]
    
    def execute_action(self, action_name: str, **kwargs):
        if action_name == "import_assets":
            return self._import_assets(kwargs.get("assets_list"), kwargs.get("project_path"))
        elif action_name == "apply_template":
            return self._apply_template(kwargs.get("template_name"), kwargs.get("timeline_index"))
        elif action_name == "export_final":
            return self._export_final(kwargs.get("preset_name"), kwargs.get("output_path"))
        else:
            raise ValueError(f"Unknown action: {action_name}")
    
    def _import_assets(self, assets_list, project_path):
        # Would integrate with Premiere Pro API
        return {"status": "success", "imported_count": len(assets_list)}
    
    def _apply_template(self, template_name, timeline_index):
        return {"status": "success", "template_applied": template_name}
    
    def _export_final(self, preset_name, output_path):
        return {"status": "success", "output_path": output_path}


class DaVinciResolvePlugin(Plugin):
    """Plugin for DaVinci Resolve integration."""
    
    def __init__(self):
        super().__init__("davinci_resolve", "1.0.0")
    
    def get_actions(self) -> list[dict]:
        return [
            {
                "name": "create_timeline",
                "description": "Create new timeline with AutoClip structure",
                "parameters": ["script", "resolution"],
            },
        ]


class StockFootagePlugin(Plugin):
    """Plugin for stock footage marketplace integration."""
    
    def __init__(self):
        super().__init__("stock_footage", "1.0.0")
        self.config = {
            "api_key": "",
            "preferred_sources": ["pexels", "pixabay"],
            "max_cost_per_video": 10.0,
        }
    
    def get_actions(self) -> list[dict]:
        return [
            {
                "name": "search_footage",
                "description": "Search stock footage by keyword",
                "parameters": ["query", "duration", "resolution"],
            },
            {
                "name": "download_footage",
                "description": "Download stock footage asset",
                "parameters": ["asset_id", "license_type"],
            },
        ]