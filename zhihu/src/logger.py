"""
日志模块：配置同时输出到控制台和文件的 Logger。
"""

import logging


def setup_logger(log_level: str, log_file: str = "crawler.log") -> logging.Logger:
    """
    配置并返回一个同时输出到控制台和文件的 Logger。

    :param log_level: 日志级别字符串，可选值：DEBUG / INFO / WARNING / ERROR
    :param log_file:  日志文件路径，默认为 crawler.log
    :return:          配置好的 logging.Logger 实例
    """
    level = getattr(logging, log_level.upper(), logging.INFO)

    logger = logging.getLogger("zhihu_crawler")
    logger.setLevel(level)

    # 避免重复添加 Handler（多次调用时）
    if logger.handlers:
        logger.handlers.clear()

    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(filename)s:%(lineno)d - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # 控制台 Handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)

    # 文件 Handler
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
