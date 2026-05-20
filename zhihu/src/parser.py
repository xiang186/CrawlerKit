from __future__ import annotations

import logging
from datetime import datetime

from .models import ArticleRecord

logger = logging.getLogger(__name__)


class ArticleParser:
    @staticmethod
    def format_date(raw_date: str | int) -> str:
        """将时间戳或日期字符串统一转换为 YYYY-MM-DD 格式。"""
        if raw_date is None or raw_date == "":
            return ""

        # Unix 时间戳（整数）
        if isinstance(raw_date, int):
            try:
                return datetime.fromtimestamp(raw_date).strftime("%Y-%m-%d")
            except (OSError, OverflowError, ValueError):
                return ""

        # 字符串类型
        if isinstance(raw_date, str):
            # 尝试 ISO 8601
            try:
                return datetime.fromisoformat(raw_date).strftime("%Y-%m-%d")
            except ValueError:
                pass

            # 尝试 dateutil
            try:
                from dateutil import parser as dateutil_parser
                return dateutil_parser.parse(raw_date).strftime("%Y-%m-%d")
            except Exception:
                logger.warning("无法解析日期格式：%s", raw_date)
                return ""

        return ""

    @staticmethod
    def parse(raw: dict) -> ArticleRecord | None:
        """从知乎热榜 API 响应的单条原始数据中提取 ArticleRecord。

        知乎热榜返回的是问题（question）条目，字段结构：
        - raw["target"]        问题主体
        - raw["detail_text"]   热度字符串，如 "550 万热度"
        - target["title"]      问题标题
        - target["id"]         问题 ID，用于拼接网页 URL
        - target["author"]     提问者信息
        - target["created"]    创建时间戳
        - target["answer_count"]   回答数
        - target["follower_count"] 关注数

        返回 None 表示条目缺少必需字段，调用方应跳过。
        """
        if not isinstance(raw, dict):
            return None

        target = raw.get("target") or {}

        title = target.get("title", "").strip()
        question_id = target.get("id")

        if not title or not question_id:
            logger.warning("条目缺少必需字段（title 或 id），已跳过：%s", raw.get("card_id"))
            return None

        # 将 API URL 转换为可访问的网页 URL
        url = f"https://www.zhihu.com/question/{question_id}"

        author_obj = target.get("author") or {}
        author = author_obj.get("name", "") if isinstance(author_obj, dict) else ""

        # 热度字符串，如 "550 万热度"
        heat = raw.get("detail_text", "")

        answer_count = int(target.get("answer_count", 0) or 0)
        follower_count = int(target.get("follower_count", 0) or 0)

        raw_date = target.get("created")
        publish_date = ArticleParser.format_date(raw_date) if raw_date is not None else ""

        return ArticleRecord(
            title=title,
            author=author,
            url=url,
            heat=heat,
            answer_count=answer_count,
            follower_count=follower_count,
            publish_date=publish_date,
        )
