# 设计文档：知乎热门文章爬虫

## 概述

本程序是一个 Python 命令行爬虫工具，用于从知乎平台抓取最热门的文章，并将结构化数据导出为 CSV 或 Excel 文件。程序采用模块化设计，将 HTTP 请求、数据解析、文件导出和日志记录分离为独立组件，便于维护和测试。

### 技术选型摘要

| 组件 | 选型 | 理由 |
|------|------|------|
| HTTP 请求 | `requests` + `requests-html` | 成熟稳定，支持 Session 管理和自定义 Header |
| HTML 解析 | `BeautifulSoup4` | 灵活的 HTML/JSON 解析，社区活跃 |
| CSV 导出 | Python 内置 `csv` 模块 | 无额外依赖，性能足够 |
| Excel 导出 | `openpyxl` | 轻量级，无需安装 Office，支持 .xlsx |
| 数据模型 | Python `dataclasses` | 类型安全，序列化方便 |
| 日志 | Python 内置 `logging` | 标准库，支持多 Handler 同时输出 |
| CLI | Python 内置 `argparse` | 标准库，功能完整 |
| 属性测试 | `hypothesis` | Python 生态最成熟的 PBT 库 |

### 知乎数据获取策略

知乎热榜通过内部 JSON API 提供结构化数据，需要登录态（Cookie）才能访问：

- **API 端点**：`GET https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=50&desktop=true`
- **认证方式**：通过请求头 `Cookie` 传入浏览器登录 Cookie
- **分页**：通过 `offset` 参数翻页，每页最多 50 条，抓取 100 条需请求 2 页
- **数据结构**：热榜条目为**问题（question）**类型，每条包含 `target`（问题主体）和 `detail_text`（热度字符串）
- **认证失败处理**：收到 401/403 时立即终止并提示用户，不执行重试

---

## 架构

程序采用分层管道架构，数据从网络层流向解析层，再流向导出层：

```
┌─────────────────────────────────────────────────────────┐
│                      CLI 入口 (main.py)                  │
│              argparse 参数解析 + 进度输出                 │
└──────────────────────┬──────────────────────────────────┘
                       │
          ┌────────────▼────────────┐
          │    Crawler（爬虫层）     │
          │  - HTTP Session 管理    │
          │  - 指数退避重试         │
          │  - 请求间隔控制         │
          └────────────┬────────────┘
                       │ List[dict] (raw JSON)
          ┌────────────▼────────────┐
          │    Parser（解析层）      │
          │  - 字段提取与映射       │
          │  - 缺失字段默认值处理   │
          │  - 日期格式化           │
          └────────────┬────────────┘
                       │ List[ArticleRecord]
          ┌────────────▼────────────┐
          │   Exporter（导出层）     │
          │  - CSV / Excel 写入     │
          │  - 目录自动创建         │
          │  - 文件命名             │
          └─────────────────────────┘

          ┌─────────────────────────┐
          │   Logger（日志层）       │  ← 贯穿所有层
          │  - 控制台 + 文件双输出  │
          │  - 可配置日志级别       │
          └─────────────────────────┘
```

---

## 组件与接口

### 1. `ArticleRecord` 数据类

```python
from dataclasses import dataclass

@dataclass
class ArticleRecord:
    title: str            # 问题标题
    author: str           # 提问者名称
    url: str              # 问题网页链接，格式 https://www.zhihu.com/question/{id}
    heat: str = ""        # 热度字符串，如 "550 万热度"
    answer_count: int = 0   # 回答数
    follower_count: int = 0 # 关注数
    publish_date: str = ""  # 发布日期，格式 YYYY-MM-DD
```

### 2. `ZhihuCrawler` 类

```python
class ZhihuCrawler:
    def __init__(self, user_agent: str, request_delay: tuple[float, float] = (1.0, 3.0),
                 cookie: str | None = None)
    def fetch_hot_list(self, count: int) -> list[ArticleRecord]
    def _fetch_page(self, offset: int, limit: int) -> list[dict]  # 单页请求，含重试
    def _request_with_retry(self, url: str, params: dict) -> requests.Response
```

**重试策略**：最多重试 3 次，等待时间为 `2^attempt` 秒（1s, 2s, 4s）。收到 401/403 时不重试，直接抛出认证错误。

### 3. `ArticleParser` 类

```python
class ArticleParser:
    @staticmethod
    def parse(raw: dict) -> ArticleRecord | None
    # 返回 None 表示文章缺少必需字段（标题或网址），调用方应跳过
    
    @staticmethod
    def format_date(raw_date: str | int) -> str
    # 将时间戳或各种日期字符串统一转换为 YYYY-MM-DD
```

### 4. `Exporter` 类

```python
class Exporter:
    @staticmethod
    def export(records: list[ArticleRecord], output_path: str, fmt: str) -> None
    # fmt: "csv" | "xlsx"
    
    @staticmethod
    def _write_csv(records: list[ArticleRecord], path: str) -> None
    
    @staticmethod
    def _write_xlsx(records: list[ArticleRecord], path: str) -> None
    
    @staticmethod
    def generate_filename(fmt: str) -> str
    # 返回 zhihu_hot_articles_YYYYMMDD_HHMMSS.csv 格式文件名
```

### 5. `setup_logger` 函数

```python
def setup_logger(log_level: str, log_file: str = "crawler.log") -> logging.Logger
# 配置同时输出到控制台和文件的 Logger
```

---

## 数据模型

### 知乎热榜 API 响应结构（实际）

```json
{
  "data": [
    {
      "type": "hot_list_feed",
      "card_id": "Q_652795560",
      "target": {
        "id": 652795560,
        "type": "question",
        "title": "为什么云南泼水节变味了？",
        "created": 1712973160,
        "answer_count": 337,
        "follower_count": 452,
        "author": {
          "name": "用户"
        }
      },
      "detail_text": "550 万热度"
    }
  ],
  "paging": {
    "is_end": false,
    "next": "..."
  }
}
```

### 字段映射表

| API 字段 | ArticleRecord 字段 | 缺失处理 |
|----------|-------------------|---------|
| `target.title` | `title` | 跳过该条目 |
| `target.id` | `url`（拼接为网页链接） | 跳过该条目 |
| `target.author.name` | `author` | `""` |
| `detail_text` | `heat` | `""` |
| `target.answer_count` | `answer_count` | `0` |
| `target.follower_count` | `follower_count` | `0` |
| `target.created` | `publish_date` | `""` |

### 日期格式化规则

- Unix 时间戳（整数）→ `datetime.fromtimestamp(ts).strftime("%Y-%m-%d")`
- ISO 8601 字符串 → `datetime.fromisoformat(s).strftime("%Y-%m-%d")`
- 其他格式 → 尝试 `dateutil.parser.parse`，失败则返回 `""`

---

## 正确性属性

*属性（Property）是在系统所有有效执行中都应成立的特征或行为——本质上是关于系统应该做什么的形式化陈述。属性是人类可读规范与机器可验证正确性保证之间的桥梁。*

### 属性 1：重试次数上界

*对于任意* 连续失败的 HTTP 请求序列，`_request_with_retry` 方法的实际重试次数不得超过 3 次，且每次重试的等待时间应满足指数退避规律（第 n 次等待时间 >= 2^(n-1) 秒）。

**验证：需求 1.3**

---

### 属性 2：请求间隔范围

*对于任意* 连续两次 HTTP 请求，它们之间的实际等待时间应在 [1.0, 3.0] 秒范围内（含边界）。

**验证：需求 1.5**

---

### 属性 3：字段提取完整性

*对于任意* 包含完整字段的热榜条目原始数据（含标题、问题 ID、提问者、热度、回答数、关注数、发布时间），`ArticleParser.parse` 应返回一个包含所有七个字段的有效 `ArticleRecord` 实例，且各字段值与原始数据一致。

**验证：需求 2.1, 2.2**

---

### 属性 4：缺失数值字段默认为零

*对于任意* 缺少 `answer_count` 或 `follower_count` 字段的条目原始数据，`ArticleParser.parse` 返回的 `ArticleRecord` 中对应字段值应为 `0`。

**验证：需求 2.3**

---

### 属性 5：缺失日期字段默认为空字符串

*对于任意* 缺少发布日期字段的文章原始数据，`ArticleParser.parse` 返回的 `ArticleRecord` 中 `publish_date` 字段应为空字符串 `""`。

**验证：需求 2.4**

---

### 属性 6：无效条目被过滤

*对于任意* 热榜列表，其中部分条目缺少标题或问题 ID 字段，经过解析后结果列表中不应包含任何缺少标题或 ID 的条目。

**验证：需求 2.5**

---

### 属性 7：日期格式化输出符合规范

*对于任意* 有效的日期输入（Unix 时间戳整数或 ISO 8601 字符串），`ArticleParser.format_date` 的输出应符合正则表达式 `^\d{4}-\d{2}-\d{2}$`。

**验证：需求 2.6**

---

### 属性 8：导出记录完整性

*对于任意* 非空的 `ArticleRecord` 列表，导出为 CSV 或 Excel 文件后，读取文件中的数据行数（不含表头）应等于输入列表的长度，且每行数据与对应 `ArticleRecord` 的字段值一致。

**验证：需求 3.1, 3.3**

---

### 属性 9：不存在目录自动创建

*对于任意* 不存在的目录路径，调用 `Exporter.export` 后，该目录应被自动创建，且文件应成功写入其中。

**验证：需求 3.6**

---

### 属性 10：无效 count 参数被拒绝

*对于任意* 小于 1 或大于 500 的整数 count 值，CLI 参数解析应拒绝该值并以非零状态码退出，不执行任何爬取操作。

**验证：需求 4.2**

---

### 属性 11：进度输出格式正确

*对于任意* 已抓取数量 x 和目标数量 y（0 <= x <= y），进度输出字符串应符合格式 `[进度] 已抓取 {x} / {y} 篇文章`。

**验证：需求 4.4**

---

### 属性 12：HTTP 请求日志包含必需字段

*对于任意* HTTP 请求（不同 URL、状态码、耗时），对应的日志条目应同时包含 URL、响应状态码和耗时（毫秒）三个字段。

**验证：需求 5.2**

---

### 属性 13：异常日志包含必需字段

*对于任意* 异常类型，捕获并记录后，日志条目应同时包含异常类型名称、异常信息和发生位置（文件名+行号）。

**验证：需求 5.3**

---

## 错误处理

| 错误场景 | 处理策略 |
|---------|---------|
| 认证失败（401/403） | 立即终止，提示用户通过 `--cookie` 传入有效 Cookie，不重试 |
| HTTP 请求失败（网络错误、超时） | 指数退避重试最多 3 次，超过后记录错误并终止 |
| HTTP 状态码非 2xx | 视为请求失败，触发重试逻辑 |
| JSON 解析失败 | 记录警告，跳过当前页，继续下一页 |
| 文章缺少标题或网址 | 记录警告，跳过该文章 |
| 文章缺少数值字段 | 默认值 0，继续处理 |
| 文章缺少日期字段 | 默认值 ""，继续处理 |
| 日期格式无法识别 | 记录警告，返回 "" |
| 输出目录不存在 | 自动创建（`os.makedirs(exist_ok=True)`） |
| 文件写入失败（权限不足等） | 记录错误日志，以非零状态码（exit code 1）退出 |
| CLI 参数无效 | `argparse` 输出错误提示，以非零状态码退出 |

---

## 测试策略

### 双轨测试方法

本项目同时采用**示例测试**和**属性测试**，两者互补：

- **示例测试**：验证具体场景、集成点和错误条件
- **属性测试**：通过随机输入验证通用属性，覆盖边界情况

### 属性测试配置

使用 [Hypothesis](https://hypothesis.readthedocs.io/) 库进行属性测试：

```bash
pip install hypothesis
```

每个属性测试配置最少 100 次迭代：

```python
from hypothesis import given, settings
from hypothesis import strategies as st

@settings(max_examples=100)
@given(st.integers(min_value=0, max_value=499))
def test_property_10_invalid_count_rejected(count_offset):
    # Feature: zhihu-crawler, Property 10: 无效 count 参数被拒绝
    invalid_count = -count_offset  # 生成 <= 0 的值
    ...
```

### 测试文件结构

```
tests/
├── test_parser.py          # 属性 3, 4, 5, 6, 7（ArticleParser 单元/属性测试）
├── test_exporter.py        # 属性 8, 9（Exporter 单元/属性测试）
├── test_crawler.py         # 属性 1, 2（Crawler 重试/间隔属性测试，使用 mock）
├── test_cli.py             # 属性 10, 11（CLI 参数验证属性测试）
├── test_logger.py          # 属性 12, 13（日志格式属性测试）
└── test_integration.py     # 集成测试（使用 responses 库 mock HTTP）
```

### 单元测试覆盖重点

- `ArticleParser.parse`：各字段缺失组合的处理
- `ArticleParser.format_date`：时间戳、ISO 字符串、无效输入
- `Exporter.generate_filename`：文件名格式验证
- `Exporter.export`：CSV 和 Excel 两种格式的写入正确性
- `ZhihuCrawler._request_with_retry`：重试次数和等待时间（mock `time.sleep`）
- CLI 参数解析：有效和无效参数组合

### 集成测试

使用 `responses` 库 mock HTTP 请求，验证完整的抓取→解析→导出流程：

```bash
pip install responses
```

测试场景：
1. 正常抓取 100 篇文章并导出 CSV
2. 部分文章缺失字段时的过滤行为
3. 服务器间歇性失败时的重试行为
