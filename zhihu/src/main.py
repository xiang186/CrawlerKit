"""
CLI 入口：解析命令行参数，驱动爬虫抓取并导出结果。
"""

import argparse
import sys

from .crawler import ZhihuCrawler
from .exporter import Exporter
from .logger import setup_logger

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

SUPPORTED_FORMATS = ("csv", "xlsx")
SUPPORTED_LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="知乎热门文章爬虫 — 抓取热榜文章并导出为 CSV 或 Excel"
    )
    parser.add_argument(
        "--count",
        type=int,
        default=100,
        help="抓取文章数量（1~500，默认 100）",
    )
    parser.add_argument(
        "--format",
        dest="fmt",
        default="csv",
        choices=SUPPORTED_FORMATS,
        help="输出格式：csv 或 xlsx（默认 csv）",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="输出文件路径（可选，未指定时自动生成文件名）",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=SUPPORTED_LOG_LEVELS,
        help="日志级别：DEBUG / INFO / WARNING / ERROR（默认 INFO）",
    )
    parser.add_argument(
        "--cookie",
        default=None,
        help="知乎登录 Cookie（从浏览器开发者工具复制，用于通过身份验证）",
    )

    args = parser.parse_args(argv)

    # 验证 --count 范围（argparse choices 不支持整数范围，手动校验）
    if args.count < 1 or args.count > 500:
        parser.error(f"--count 的值必须在 1 到 500 之间，当前值：{args.count}")

    return args


def main(argv=None) -> None:
    args = parse_args(argv)

    # 初始化日志
    logger = setup_logger(args.log_level)
    logger.info(
        "启动爬虫：count=%d, format=%s, output=%s, log_level=%s",
        args.count,
        args.fmt,
        args.output or "（自动生成）",
        args.log_level,
    )

    # 创建爬虫并抓取
    crawler = ZhihuCrawler(user_agent=DEFAULT_USER_AGENT, logger=logger, cookie=args.cookie)
    articles = crawler.fetch_hot_list(args.count)

    logger.info("抓取完成，共获取 %d 篇文章。", len(articles))

    # 确定输出路径
    output_path = args.output or Exporter.generate_filename(args.fmt)

    # 导出文件
    Exporter.export(articles, output_path, args.fmt)

    print(f"[完成] 已将 {len(articles)} 篇文章导出至：{output_path}")


if __name__ == "__main__":
    main()
