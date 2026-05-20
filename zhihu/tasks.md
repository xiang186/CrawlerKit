# 实现计划：知乎热门文章爬虫

## 概述

按照分层管道架构，依次实现数据模型、日志模块、解析层、爬虫层、导出层和 CLI 入口，最后通过集成测试将各层串联验证。

## 任务

- [x] 1. 初始化项目结构与依赖配置
  - 创建项目目录结构：`src/`（含 `__init__.py`）、`tests/`
  - 创建 `requirements.txt`，写入依赖：`requests`、`beautifulsoup4`、`openpyxl`、`python-dateutil`、`hypothesis`、`responses`
  - 创建 `README.md`，说明安装和运行方式
  - _需求：4.1_

- [x] 2. 实现 `ArticleRecord` 数据类
  - [x] 2.1 创建 `src/models.py`，定义 `ArticleRecord` dataclass
    - 字段：`title: str`、`author: str`、`url: str`、`read_count: int`、`like_count: int`、`publish_date: str`
    - _需求：2.2_

- [x] 3. 实现日志模块
  - [x] 3.1 创建 `src/logger.py`，实现 `setup_logger` 函数
    - 同时配置控制台 Handler 和文件 Handler（输出至 `crawler.log`）
    - 支持通过参数设置日志级别
    - _需求：5.1, 5.4_

- [x] 4. 实现解析层 `ArticleParser`
  - [x] 4.1 创建 `src/parser.py`，实现 `ArticleParser` 类
    - 实现 `format_date` 静态方法：支持 Unix 时间戳、ISO 8601 字符串，失败返回 `""`
    - 实现 `parse` 静态方法：提取六个字段，缺少 title/url 返回 `None`，缺少数值字段默认 `0`，缺少日期默认 `""`
    - _需求：2.1, 2.2, 2.3, 2.4, 2.5, 2.6_

  - [ ]* 4.2 为 `ArticleParser` 编写属性测试（`tests/test_parser.py`）
    - **属性 3：字段提取完整性** — 对任意包含完整字段的原始数据，`parse` 返回包含所有六个字段的有效 `ArticleRecord`
    - **验证：需求 2.1, 2.2**

  - [ ]* 4.3 为 `ArticleParser` 编写属性测试（`tests/test_parser.py`）
    - **属性 4：缺失数值字段默认为零** — 对任意缺少 `read_count` 或 `voteup_count` 的原始数据，对应字段值为 `0`
    - **验证：需求 2.3**

  - [ ]* 4.4 为 `ArticleParser` 编写属性测试（`tests/test_parser.py`）
    - **属性 5：缺失日期字段默认为空字符串** — 对任意缺少日期字段的原始数据，`publish_date` 为 `""`
    - **验证：需求 2.4**

  - [ ]* 4.5 为 `ArticleParser` 编写属性测试（`tests/test_parser.py`）
    - **属性 6：无效文章被过滤** — 对任意缺少 title 或 url 的文章列表，解析后结果不含此类文章
    - **验证：需求 2.5**

  - [ ]* 4.6 为 `ArticleParser.format_date` 编写属性测试（`tests/test_parser.py`）
    - **属性 7：日期格式化输出符合规范** — 对任意有效日期输入，输出符合正则 `^\d{4}-\d{2}-\d{2}$`
    - **验证：需求 2.6**

- [x] 5. 检查点 — 确保所有测试通过
  - 确保所有测试通过，如有问题请向用户反馈。

- [x] 6. 实现爬虫层 `ZhihuCrawler`
  - [x] 6.1 创建 `src/crawler.py`，实现 `ZhihuCrawler` 类
    - 实现 `__init__`：初始化 `requests.Session`，设置 User-Agent Header，配置请求间隔范围
    - 实现 `_request_with_retry`：指数退避重试最多 3 次（等待 1s/2s/4s），记录每次请求的 URL、状态码、耗时
    - 实现 `_fetch_page`：调用知乎热榜 API，解析 JSON，返回 `list[dict]`
    - 实现 `fetch_hot_list`：循环分页抓取直到达到 count，每页请求间随机等待 1~3 秒，调用 `ArticleParser.parse` 过滤无效文章
    - _需求：1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 5.2, 5.3_

  - [ ]* 6.2 为 `ZhihuCrawler` 编写属性测试（`tests/test_crawler.py`）
    - **属性 1：重试次数上界** — 对任意连续失败序列，实际重试次数不超过 3 次，等待时间满足指数退避（mock `time.sleep`）
    - **验证：需求 1.3**

  - [ ]* 6.3 为 `ZhihuCrawler` 编写属性测试（`tests/test_crawler.py`）
    - **属性 2：请求间隔范围** — 对任意连续两次请求，等待时间在 [1.0, 3.0] 秒范围内（mock `time.sleep` 和 `random.uniform`）
    - **验证：需求 1.5**

- [x] 7. 实现导出层 `Exporter`
  - [x] 7.1 创建 `src/exporter.py`，实现 `Exporter` 类
    - 实现 `generate_filename`：返回 `zhihu_hot_articles_YYYYMMDD_HHMMSS.{fmt}` 格式文件名
    - 实现 `_write_csv`：使用内置 `csv` 模块写入表头（`标题`、`作者`、`文章网址`、`阅读数量`、`点赞数量`、`发布日期`）和数据行
    - 实现 `_write_xlsx`：使用 `openpyxl` 写入相同表头和数据行
    - 实现 `export`：调用 `os.makedirs(exist_ok=True)` 确保目录存在，根据 `fmt` 分发到对应写入方法，写入失败记录错误并以 exit code 1 退出
    - _需求：3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7_

  - [ ]* 7.2 为 `Exporter` 编写属性测试（`tests/test_exporter.py`）
    - **属性 8：导出记录完整性** — 对任意非空 `ArticleRecord` 列表，导出后读取文件的数据行数等于输入列表长度，且字段值一致
    - **验证：需求 3.1, 3.3**

  - [ ]* 7.3 为 `Exporter` 编写属性测试（`tests/test_exporter.py`）
    - **属性 9：不存在目录自动创建** — 对任意不存在的目录路径，调用 `export` 后目录被创建且文件写入成功
    - **验证：需求 3.6**

- [x] 8. 检查点 — 确保所有测试通过
  - 确保所有测试通过，如有问题请向用户反馈。

- [x] 9. 实现 CLI 入口
  - [x] 9.1 创建 `src/main.py`，实现 `argparse` 参数解析
    - 参数：`--count`（默认 100，范围 1~500）、`--format`（可选 `csv`/`xlsx`，默认 `csv`）、`--output`（可选）、`--log-level`（可选，默认 `INFO`）
    - `--count` 超出范围时输出错误提示并以非零状态码退出
    - `--format` 不支持时输出错误提示并以非零状态码退出
    - 主流程：初始化 Logger → 创建 Crawler → 调用 `fetch_hot_list` → 打印进度 `[进度] 已抓取 X / Y 篇文章` → 调用 Exporter 导出
    - _需求：4.1, 4.2, 4.3, 4.4_

  - [ ]* 9.2 为 CLI 编写属性测试（`tests/test_cli.py`）
    - **属性 10：无效 count 参数被拒绝** — 对任意小于 1 或大于 500 的整数，CLI 以非零状态码退出，不执行爬取
    - **验证：需求 4.2**

  - [ ]* 9.3 为 CLI 编写属性测试（`tests/test_cli.py`）
    - **属性 11：进度输出格式正确** — 对任意 0 <= x <= y，进度字符串符合格式 `[进度] 已抓取 {x} / {y} 篇文章`
    - **验证：需求 4.4**

- [ ] 10. 实现日志格式属性测试
  - [ ]* 10.1 为日志模块编写属性测试（`tests/test_logger.py`）
    - **属性 12：HTTP 请求日志包含必需字段** — 对任意 HTTP 请求，日志条目同时包含 URL、响应状态码和耗时（毫秒）
    - **验证：需求 5.2**

  - [ ]* 10.2 为日志模块编写属性测试（`tests/test_logger.py`）
    - **属性 13：异常日志包含必需字段** — 对任意异常类型，日志条目同时包含异常类型名称、异常信息和发生位置（文件名+行号）
    - **验证：需求 5.3**

- [x] 11. 集成测试与串联验证
  - [x] 11.1 创建 `tests/test_integration.py`，使用 `responses` 库 mock HTTP 请求
    - 场景 1：正常抓取 100 篇文章并导出 CSV，验证文件行数和字段值
    - 场景 2：部分文章缺失 title/url 时，验证过滤行为（输出文件不含无效文章）
    - 场景 3：服务器间歇性失败时，验证重试后成功完成抓取
    - _需求：1.1, 1.2, 1.3, 2.5, 3.1_

- [x] 12. 最终检查点 — 确保所有测试通过
  - 确保所有测试通过，如有问题请向用户反馈。

## 备注

- 标有 `*` 的子任务为可选项，可跳过以加快 MVP 交付
- 每个任务均引用了具体需求条款，便于追溯
- 属性测试使用 `hypothesis` 库，每个属性最少运行 100 次迭代
- 集成测试使用 `responses` 库 mock HTTP，无需真实网络请求
