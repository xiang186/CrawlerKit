"""
知乎热榜爬虫插件
"""
import asyncio
import os
import sys
from datetime import datetime
from typing import Any, Callable

from app.models import CrawlerPlugin, ParamDefinition


class ZhihuCrawlerPlugin(CrawlerPlugin):
    @property
    def name(self) -> str:
        return "zhihu"

    @property
    def label(self) -> str:
        return "知乎热榜"

    @property
    def description(self) -> str:
        return "抓取知乎热榜问题，导出为 CSV 或 Excel"

    @property
    def params(self) -> list[ParamDefinition]:
        return [
            ParamDefinition(
                name="cookie",
                label="知乎 Cookie",
                type="string",
                required=True,
            ),
            ParamDefinition(
                name="count",
                label="抓取数量",
                type="integer",
                required=False,
                default=100,
                min=1,
                max=500,
            ),
            ParamDefinition(
                name="fmt",
                label="输出格式",
                type="select",
                required=False,
                default="csv",
                options=["csv", "xlsx"],
            ),
        ]

    async def run(
        self,
        params: dict[str, Any],
        output_dir: str,
        progress_callback: Callable[[int], None],
    ) -> str:
        """执行知乎热榜爬取，返回结果文件的绝对路径"""

        def _run_crawler() -> str:
            # 动态添加 zhihu 目录到 sys.path
            # 优先使用环境变量 ZHIHU_SRC_PATH
            # 未设置时自动推断：相对于本文件向上两级找 zhihu/
            zhihu_path = os.environ.get("ZHIHU_SRC_PATH")
            if not zhihu_path:
                # __file__ = .../CrawlerKit/backend/app/plugins/zhihu_plugin.py
                # 向上 4 级到 CrawlerKit/，再拼接 zhihu
                plugin_dir = os.path.dirname(os.path.abspath(__file__))
                zhihu_path = os.path.normpath(
                    os.path.join(plugin_dir, "..", "..", "..", "zhihu")
                )
            if zhihu_path not in sys.path:
                sys.path.insert(0, zhihu_path)

            from src.crawler import ZhihuCrawler
            from src.exporter import Exporter

            cookie: str = params["cookie"]
            count: int = int(params.get("count", 100))
            fmt: str = params.get("fmt", "csv")
            job_id: str = params.get("_job_id", "unknown")

            user_agent = (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            )
            crawler = ZhihuCrawler(user_agent=user_agent, cookie=cookie)

            # 调用爬虫抓取，fetch_hot_list 内部处理分页
            records = crawler.fetch_hot_list(count)

            # 上报最终进度
            progress_callback(len(records))

            # 生成输出文件路径
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            job_id_prefix = job_id[:8]
            filename = f"zhihu_{job_id_prefix}_{timestamp}.{fmt}"
            output_path = os.path.join(output_dir, filename)

            Exporter.export(records, output_path, fmt)
            return os.path.abspath(output_path)

        return await asyncio.to_thread(_run_crawler)
