"""
爬虫模块：负责从知乎热榜 API 抓取文章数据。
"""

from __future__ import annotations

import logging
import random
import time
from typing import Optional

import requests

from .models import ArticleRecord
from .parser import ArticleParser

ZHIHU_HOT_API = "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total"
MAX_RETRIES = 3
PAGE_LIMIT = 50


class ZhihuCrawler:
    def __init__(
        self,
        user_agent: str,
        request_delay: tuple = (1.0, 3.0),
        logger: Optional[logging.Logger] = None,
        cookie: Optional[str] = None,
    ) -> None:
        self.request_delay = request_delay
        self.logger = logger or logging.getLogger(__name__)

        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": user_agent,
            "Referer": "https://www.zhihu.com/",
            "Origin": "https://www.zhihu.com",
            "x-requested-with": "fetch",
            "x-zse-93": "101_3_3.0",
        })
        if cookie:
            self.session.headers.update({"Cookie": cookie})

    def _request_with_retry(self, url: str, params: dict) -> requests.Response:
        """发送 HTTP 请求，失败时按指数退避最多重试 3 次（等待 1s/2s/4s）。"""
        last_exc: Optional[Exception] = None

        for attempt in range(MAX_RETRIES):
            wait = 2 ** attempt  # 1s, 2s, 4s
            if attempt > 0:
                self.logger.info("第 %d 次重试，等待 %ds …", attempt, wait)
                time.sleep(wait)

            start = time.time()
            try:
                response = self.session.get(url, params=params, timeout=10)
                elapsed_ms = (time.time() - start) * 1000
                self.logger.info(
                    "请求 %s | 状态码 %d | 耗时 %.1f ms",
                    url,
                    response.status_code,
                    elapsed_ms,
                )
                # 认证失败不重试，直接抛出
                if response.status_code in (401, 403):
                    try:
                        err = response.json().get("error", {})
                        msg = err.get("message", response.text)
                    except Exception:
                        msg = response.text
                    raise RuntimeError(
                        f"知乎认证失败（{response.status_code}）：{msg}\n"
                        "请通过 --cookie 参数传入浏览器 Cookie。"
                    )
                response.raise_for_status()
                return response
            except requests.RequestException as exc:
                elapsed_ms = (time.time() - start) * 1000
                self.logger.warning(
                    "请求失败（第 %d/%d 次）%s | 耗时 %.1f ms | %s: %s",
                    attempt + 1,
                    MAX_RETRIES,
                    url,
                    elapsed_ms,
                    type(exc).__name__,
                    exc,
                )
                last_exc = exc

        raise RuntimeError(
            f"请求 {url} 在重试 {MAX_RETRIES} 次后仍然失败"
        ) from last_exc

    def _fetch_page(self, offset: int, limit: int) -> list[dict]:
        """请求知乎热榜 API 的单页数据，返回原始 data 列表。"""
        params = {"limit": limit, "offset": offset, "desktop": "true"}
        try:
            response = self._request_with_retry(ZHIHU_HOT_API, params)
            data = response.json().get("data", [])
            return data if isinstance(data, list) else []
        except Exception as exc:
            self.logger.error(
                "获取第 offset=%d 页数据失败 | %s: %s",
                offset,
                type(exc).__name__,
                exc,
                exc_info=True,
            )
            raise

    def fetch_hot_list(self, count: int) -> list[ArticleRecord]:
        """分页抓取热榜文章，直到达到 count 篇（或数据耗尽）。"""
        articles: list[ArticleRecord] = []
        offset = 0

        while len(articles) < count:
            remaining = count - len(articles)
            limit = min(PAGE_LIMIT, remaining)

            # 非首页请求前随机等待
            if offset > 0:
                delay = random.uniform(self.request_delay[0], self.request_delay[1])
                self.logger.debug("等待 %.2f 秒后请求下一页…", delay)
                time.sleep(delay)

            try:
                raw_items = self._fetch_page(offset, limit)
            except Exception as exc:
                self.logger.error(
                    "抓取失败，已终止。已抓取 %d 篇文章。%s: %s",
                    len(articles),
                    type(exc).__name__,
                    exc,
                )
                break

            if not raw_items:
                self.logger.info("API 返回空数据，已到达末尾。")
                break

            for item in raw_items:
                record = ArticleParser.parse(item)
                if record is None:
                    continue
                articles.append(record)
                print(f"[进度] 已抓取 {len(articles)} / {count} 篇文章")
                if len(articles) >= count:
                    break

            offset += limit

        return articles
