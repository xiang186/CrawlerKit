FROM python:3.11-slim AS base
WORKDIR /app

# 安装依赖（路径相对于 build context，即 CrawlerKit/）
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt  -i https://mirrors.aliyun.com/pypi/simple

# 复制后端应用代码
COPY backend/app/ ./app/

# 复制知乎爬虫代码
COPY zhihu/ ./zhihu/

# 创建结果目录
RUN mkdir -p /app/results

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
