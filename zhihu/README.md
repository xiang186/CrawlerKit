# 知乎热榜爬虫

自动抓取知乎热榜问题，导出为 CSV 或 Excel 文件。

## 安装

```bash
pip install -r requirements.txt
```

## 获取 Cookie（必须）

知乎 API 需要登录态，运行前需从浏览器获取 Cookie：

1. 浏览器登录 `https://www.zhihu.com`
2. 按 F12 → Network 标签
3. 刷新页面，点击任意对 `zhihu.com` 的请求
4. 在 Request Headers 中找到 `Cookie`，复制整行的值

## 使用方法

```bash
# 抓取默认 100 条，导出为 CSV
python -m src.main --cookie "你的cookie"

# 指定抓取数量
python -m src.main --cookie "你的cookie" --count 50

# 导出为 Excel 格式
python -m src.main --cookie "你的cookie" --format xlsx

# 指定输出路径
python -m src.main --cookie "你的cookie" --output ./output/result.csv

# 设置日志级别
python -m src.main --cookie "你的cookie" --log-level DEBUG
```

## 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--cookie` | 知乎登录 Cookie（必填） | 无 |
| `--count` | 抓取数量（1~500） | 100 |
| `--format` | 输出格式：`csv` 或 `xlsx` | csv |
| `--output` | 输出文件路径 | 当前目录，自动命名 |
| `--log-level` | 日志级别：`DEBUG`/`INFO`/`WARNING`/`ERROR` | INFO |

## 输出字段

| 字段 | 说明 |
|------|------|
| 标题 | 热榜问题标题 |
| 提问者 | 提问者用户名 |
| 网址 | 问题页面链接（`zhihu.com/question/xxx`） |
| 热度 | 热度值，如"550 万热度" |
| 回答数 | 该问题的回答数量 |
| 关注数 | 关注该问题的用户数 |
| 发布日期 | 问题创建日期，格式 YYYY-MM-DD |

## 运行测试

```bash
python -m pytest tests/
```

## 输出文件

文件名格式：`zhihu_hot_articles_YYYYMMDD_HHMMSS.csv`（或 `.xlsx`）

运行日志保存至 `crawler.log`。
