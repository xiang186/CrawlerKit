"""
集成测试：使用 responses 库 mock HTTP 请求，验证完整的抓取→解析→导出流程。

验证需求：1.1, 1.2, 1.3, 2.5, 3.1
"""

import csv
import json
import os
import tempfile
from unittest.mock import patch

import responses as responses_lib

from zhihu.src.crawler import ZhihuCrawler, ZHIHU_HOT_API
from zhihu.src.exporter import Exporter

# ──────────────────────────────────────────────
# 辅助函数
# ──────────────────────────────────────────────

def _make_item(idx: int, title: str | None = None, url: str | None = None) -> dict:
    """构造单条热榜原始数据。"""
    return {
        "target": {
            "type": "article",
            "id": idx,
            "title": title if title is not None else f"测试文章标题 {idx}",
            "url": url if url is not None else f"https://zhuanlan.zhihu.com/p/{idx}",
            "author": {"name": f"作者{idx}"},
            "voteup_count": idx * 10,
            "read_count": idx * 100,
            "created": 1700000000 + idx,
        }
    }


def _make_response_body(items: list[dict]) -> str:
    return json.dumps({"data": items, "paging": {"is_end": True, "next": ""}})


def _read_csv(path: str) -> list[list[str]]:
    """读取 CSV 文件，返回所有行（含表头）。"""
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.reader(f))


# ──────────────────────────────────────────────
# 场景 1：正常抓取 10 篇文章并导出 CSV
# ──────────────────────────────────────────────

@responses_lib.activate
def test_normal_fetch_and_export_csv():
    """
    场景 1：正常抓取 10 篇文章并导出 CSV。
    验证文件行数（含表头）和字段值。
    需求：1.1, 1.2, 3.1
    """
    count = 10
    items = [_make_item(i) for i in range(1, count + 1)]

    responses_lib.add(
        responses_lib.GET,
        ZHIHU_HOT_API,
        body=_make_response_body(items),
        status=200,
        content_type="application/json",
    )

    crawler = ZhihuCrawler(user_agent="TestAgent/1.0", request_delay=(0, 0))

    with patch("time.sleep"):
        records = crawler.fetch_hot_list(count)

    assert len(records) == count

    tmpdir = tempfile.mkdtemp()
    output_path = os.path.join(tmpdir, "output.csv")
    Exporter.export(records, output_path, "csv")

    rows = _read_csv(output_path)

    # 含表头共 count+1 行
    assert len(rows) == count + 1, f"期望 {count + 1} 行，实际 {len(rows)} 行"

    # 验证表头
    assert rows[0] == ["标题", "作者", "文章网址", "阅读数量", "点赞数量", "发布日期"]

    # 验证第一条数据行字段值
    first = rows[1]
    assert first[0] == "测试文章标题 1"
    assert first[1] == "作者1"
    assert first[2] == "https://zhuanlan.zhihu.com/p/1"
    assert first[3] == "100"   # read_count = 1 * 100
    assert first[4] == "10"    # like_count  = 1 * 10


# ──────────────────────────────────────────────
# 场景 2：部分文章缺失 title/url，验证过滤行为
# ──────────────────────────────────────────────

@responses_lib.activate
def test_filter_invalid_articles():
    """
    场景 2：部分文章缺失 title 或 url 时，验证过滤行为。
    输出文件不含无效文章。
    需求：2.5
    """
    valid_items = [_make_item(i) for i in range(1, 6)]          # 5 篇有效
    invalid_no_title = [_make_item(i, title="") for i in range(6, 9)]   # 3 篇无 title
    invalid_no_url = [_make_item(i, url="") for i in range(9, 12)]      # 3 篇无 url

    all_items = valid_items + invalid_no_title + invalid_no_url

    responses_lib.add(
        responses_lib.GET,
        ZHIHU_HOT_API,
        body=_make_response_body(all_items),
        status=200,
        content_type="application/json",
    )

    crawler = ZhihuCrawler(user_agent="TestAgent/1.0", request_delay=(0, 0))

    with patch("time.sleep"):
        # 请求 5 篇，API 返回 11 条（含 6 条无效），只有 5 条有效
        records = crawler.fetch_hot_list(5)

    assert len(records) == 5

    # 确认所有记录都有 title 和 url
    for r in records:
        assert r.title, "记录不应包含空 title"
        assert r.url, "记录不应包含空 url"

    tmpdir = tempfile.mkdtemp()
    output_path = os.path.join(tmpdir, "filtered.csv")
    Exporter.export(records, output_path, "csv")

    rows = _read_csv(output_path)
    # 5 条有效数据 + 1 行表头
    assert len(rows) == 6, f"期望 6 行，实际 {len(rows)} 行"

    # 确认 CSV 中无空 title 或空 url
    for row in rows[1:]:
        assert row[0], "CSV 中不应有空 title"
        assert row[2], "CSV 中不应有空 url"


# ──────────────────────────────────────────────
# 场景 3：服务器第一次失败、第二次成功，验证重试
# ──────────────────────────────────────────────

@responses_lib.activate
def test_retry_on_server_failure():
    """
    场景 3：服务器第一次返回 500，第二次返回 200。
    验证重试后成功完成抓取。
    需求：1.3
    """
    count = 3
    items = [_make_item(i) for i in range(1, count + 1)]

    # 第一次请求：500 错误
    responses_lib.add(
        responses_lib.GET,
        ZHIHU_HOT_API,
        status=500,
        content_type="application/json",
        body="Internal Server Error",
    )
    # 第二次请求：200 成功
    responses_lib.add(
        responses_lib.GET,
        ZHIHU_HOT_API,
        body=_make_response_body(items),
        status=200,
        content_type="application/json",
    )

    crawler = ZhihuCrawler(user_agent="TestAgent/1.0", request_delay=(0, 0))

    with patch("time.sleep"):
        records = crawler.fetch_hot_list(count)

    assert len(records) == count

    tmpdir = tempfile.mkdtemp()
    output_path = os.path.join(tmpdir, "retry.csv")
    Exporter.export(records, output_path, "csv")

    rows = _read_csv(output_path)
    assert len(rows) == count + 1, f"期望 {count + 1} 行，实际 {len(rows)} 行"
