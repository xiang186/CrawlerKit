"""
导出层：将 ArticleRecord 列表写入 CSV 或 Excel 文件。
"""

import csv
import logging
import os
import sys
from datetime import datetime

import openpyxl

from .models import ArticleRecord

logger = logging.getLogger("zhihu_crawler")

HEADERS = ["标题", "提问者", "网址", "热度", "回答数", "关注数", "发布日期"]


class Exporter:
    @staticmethod
    def generate_filename(fmt: str) -> str:
        """返回 zhihu_hot_articles_YYYYMMDD_HHMMSS.{fmt} 格式文件名。"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"zhihu_hot_articles_{timestamp}.{fmt}"

    @staticmethod
    def _write_csv(records: list[ArticleRecord], path: str) -> None:
        """使用内置 csv 模块写入 CSV 文件（UTF-8-BOM 编码，方便 Excel 打开）。"""
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(HEADERS)
            for r in records:
                writer.writerow([
                    r.title,
                    r.author,
                    r.url,
                    r.heat,
                    r.answer_count,
                    r.follower_count,
                    r.publish_date,
                ])

    @staticmethod
    def _write_xlsx(records: list[ArticleRecord], path: str) -> None:
        """使用 openpyxl 写入 Excel 文件。"""
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(HEADERS)
        for r in records:
            ws.append([
                r.title,
                r.author,
                r.url,
                r.heat,
                r.answer_count,
                r.follower_count,
                r.publish_date,
            ])
        wb.save(path)

    @staticmethod
    def export(records: list[ArticleRecord], output_path: str, fmt: str) -> None:
        """
        将记录导出到指定路径。

        :param records:     ArticleRecord 列表
        :param output_path: 输出文件完整路径
        :param fmt:         格式，"csv" 或 "xlsx"
        """
        dir_name = os.path.dirname(output_path)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)

        try:
            if fmt == "csv":
                Exporter._write_csv(records, output_path)
            else:
                Exporter._write_xlsx(records, output_path)
        except Exception as e:
            logger.error(
                "文件写入失败：%s — %s",
                output_path,
                e,
                exc_info=True,
            )
            sys.exit(1)
