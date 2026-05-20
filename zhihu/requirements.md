# 需求文档

## 简介

本功能开发一个 Python 爬虫程序，用于从知乎平台自动抓取热榜上最热门的 100 个问题，并将数据汇总导出为结构化表格文件（CSV 或 Excel 格式），供用户进行数据分析和参考。

知乎热榜返回的是**热门问题**条目，每条包含标题、提问者、热度、回答数、关注数和发布日期等信息。

## 词汇表

- **Crawler（爬虫）**：负责发送 HTTP 请求、解析响应内容并提取目标数据的程序模块
- **HotItem（热榜条目）**：知乎热榜中的单条问题记录
- **Exporter（导出器）**：负责将结构化数据写入 CSV 或 Excel 文件的模块
- **HotList（热榜）**：知乎平台按热度排序的问题列表
- **ArticleRecord（热榜记录）**：包含单条热榜问题所有字段的数据结构，字段包括标题、提问者、网址、热度、回答数、关注数、发布日期

---

## 需求

### 需求 1：抓取知乎热榜列表

**用户故事：** 作为数据分析师，我希望程序能自动从知乎获取最热门的 100 个问题，以便我无需手动浏览即可获得热门内容列表。

#### 验收标准

1. WHEN 程序启动时，THE Crawler SHALL 访问知乎热榜 API 并获取问题列表
2. THE Crawler SHALL 抓取不少于 100 条热榜问题的基本信息
3. IF 请求知乎服务器失败，THEN THE Crawler SHALL 按指数退避策略最多重试 3 次，并在每次重试前等待不少于 1 秒
4. IF 重试 3 次后仍然失败，THEN THE Crawler SHALL 记录错误日志并终止程序，同时输出已成功抓取的条目数量
5. WHILE 抓取过程进行中，THE Crawler SHALL 在每次请求之间随机等待 1 至 3 秒，以避免对服务器造成过大压力
6. THE Crawler SHALL 使用可配置的 User-Agent 请求头模拟浏览器访问
7. THE Crawler SHALL 支持通过 `--cookie` 参数传入知乎登录 Cookie，用于通过身份验证
8. IF 服务器返回 401 或 403 认证错误，THEN THE Crawler SHALL 立即终止并提示用户通过 `--cookie` 参数传入有效 Cookie，不执行重试

---

### 需求 2：提取热榜条目详细字段

**用户故事：** 作为数据分析师，我希望每条热榜问题都包含标题、提问者、网址、热度、回答数、关注数和发布日期，以便我能对热榜内容进行多维度分析。

#### 验收标准

1. WHEN Crawler 成功获取热榜数据时，THE Crawler SHALL 从每条条目中提取以下字段：问题标题、提问者名称、问题网址、热度、回答数、关注数、发布日期
2. THE Crawler SHALL 将提取的数据存储为 ArticleRecord 结构
3. IF 某条目的回答数或关注数字段无法获取，THEN THE Crawler SHALL 将该字段值记录为 `0`
4. IF 某条目的发布日期字段无法获取，THEN THE Crawler SHALL 将该字段值记录为空字符串
5. IF 某条目的标题或问题 ID 字段无法获取，THEN THE Crawler SHALL 跳过该条目并记录警告日志
6. THE Crawler SHALL 将发布日期统一格式化为 `YYYY-MM-DD` 格式
7. THE Crawler SHALL 将问题网址由 API 内部地址转换为可访问的网页链接，格式为 `https://www.zhihu.com/question/{id}`

---

### 需求 3：导出数据为表格文件

**用户故事：** 作为数据分析师，我希望抓取结果能以 CSV 或 Excel 格式保存，以便我使用常用工具直接打开和分析数据。

#### 验收标准

1. WHEN 所有文章数据抓取完成后，THE Exporter SHALL 将所有 ArticleRecord 写入文件
2. THE Exporter SHALL 支持导出为 CSV 格式（默认）和 Excel（.xlsx）格式，由命令行参数 `--format` 控制
3. THE Exporter SHALL 在输出文件的第一行写入列标题：`标题`、`提问者`、`网址`、`热度`、`回答数`、`关注数`、`发布日期`
4. THE Exporter SHALL 默认将文件保存至当前工作目录，文件名格式为 `zhihu_hot_articles_YYYYMMDD_HHMMSS.csv`（或 `.xlsx`）
5. WHERE 用户通过命令行参数 `--output` 指定输出路径，THE Exporter SHALL 将文件保存至指定路径
6. IF 指定的输出目录不存在，THEN THE Exporter SHALL 自动创建该目录
7. IF 文件写入失败，THEN THE Exporter SHALL 记录错误日志并以非零状态码退出程序

---

### 需求 4：命令行接口

**用户故事：** 作为开发者，我希望通过命令行参数控制爬虫行为，以便灵活调整抓取数量和输出格式。

#### 验收标准

1. THE Crawler SHALL 提供命令行接口，支持以下参数：`--cookie`（知乎登录 Cookie）、`--count`（抓取数量，默认 100）、`--format`（输出格式，可选 `csv` 或 `xlsx`，默认 `csv`）、`--output`（输出文件路径）
2. IF 用户传入 `--count` 参数值小于 1 或大于 500，THEN THE Crawler SHALL 输出错误提示并以非零状态码退出
3. IF 用户传入不支持的 `--format` 值，THEN THE Crawler SHALL 输出错误提示并以非零状态码退出
4. WHEN 程序运行时，THE Crawler SHALL 向标准输出打印当前抓取进度，格式为 `[进度] 已抓取 X / Y 篇文章`

---

### 需求 5：日志记录

**用户故事：** 作为开发者，我希望程序运行时输出结构化日志，以便排查问题和监控运行状态。

#### 验收标准

1. THE Crawler SHALL 将运行日志同时输出至控制台和日志文件 `crawler.log`
2. THE Crawler SHALL 记录每次 HTTP 请求的 URL、响应状态码和耗时（毫秒）
3. IF 发生任何异常，THEN THE Crawler SHALL 记录异常类型、异常信息和发生位置
4. THE Crawler SHALL 支持通过命令行参数 `--log-level` 设置日志级别，可选值为 `DEBUG`、`INFO`、`WARNING`、`ERROR`，默认为 `INFO`
