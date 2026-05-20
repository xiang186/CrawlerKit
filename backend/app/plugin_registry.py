from app.models import CrawlerPlugin


class PluginRegistry:
    def __init__(self) -> None:
        self._plugins: dict[str, CrawlerPlugin] = {}

    def register(self, plugin: CrawlerPlugin) -> None:
        self._plugins[plugin.name] = plugin

    def get(self, name: str) -> CrawlerPlugin | None:
        return self._plugins.get(name)

    def list_all(self) -> list[CrawlerPlugin]:
        return list(self._plugins.values())
