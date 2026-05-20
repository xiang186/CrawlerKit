# CrawlerKit

CrawlerKit 是一个前后端分离的爬虫合集 Web 平台。用户通过浏览器界面选择爬虫、填写参数、触发后台异步爬取任务，并在完成后下载结果文件（CSV 或 Excel）。

第一期集成**知乎热榜爬虫**，支持自定义抓取数量和导出格式。

---

## 快速启动（Docker）

### 前置条件

- 已安装 [Docker](https://docs.docker.com/get-docker/)（含 Docker Compose）

### 一键启动（后台运行）

在 `CrawlerKit/` 目录下执行：

```bash
docker compose up --build -d
```

启动完成后，打开浏览器访问：

```
http://localhost
```

### 常用命令

```bash
# 查看运行状态
docker compose ps

# 查看实时日志
docker compose logs -f

# 查看某个服务的日志
docker compose logs -f backend

# 停止服务
docker compose down

# 停止并删除数据卷
docker compose down -v
```

---

## 访问地址

| 服务 | 地址 |
|------|------|
| 前端界面 | http://localhost |
| 后端 API 文档 | http://localhost/api/docs（通过 Nginx 反向代理） |

---

## 环境变量说明

后端服务支持以下环境变量（在 `docker-compose.yml` 中配置）：

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `RESULTS_DIR` | `/app/results` | 爬取结果文件存储目录 |
| `ZHIHU_SRC_PATH` | 自动推断 | 知乎爬虫源码目录，Docker 中无需设置 |

---

## 本地开发

### 后端

```bash
cd CrawlerKit/backend

# 创建虚拟环境（推荐）
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安装依赖（含知乎爬虫依赖）
pip install -r requirements.txt

# 启动开发服务器
uvicorn app.main:app --reload --port 8000
```

后端 API 文档：http://localhost:8000/docs

> 本地开发时无需设置 `ZHIHU_SRC_PATH`，插件会自动推断路径。

### 前端

```bash
cd CrawlerKit/frontend

# 安装依赖
npm install --registry=https://registry.npmmirror.com

# 启动开发服务器（监听所有网卡，局域网可访问）
npm run dev -- --host
```

前端开发地址：
- 本机：http://localhost:5173
- 局域网：http://{服务器IP}:5173

> `vite.config.ts` 已将 `/api` 代理到 `http://127.0.0.1:8000`，本地开发时需同时启动后端服务。

---

## 如何添加新爬虫

1. 在 `backend/app/plugins/` 下新建 `your_plugin.py`，继承 `CrawlerPlugin` 并实现所有抽象方法
2. 在 `backend/app/main.py` 的 `startup_event` 中注册新插件
3. 前端无需任何修改，会自动显示新爬虫的参数表单

---

## 项目结构

```
CrawlerKit/
├── backend/                     # FastAPI 后端
│   ├── app/
│   │   ├── main.py              # FastAPI 应用入口，路由定义
│   │   ├── models.py            # 数据模型（CrawlerPlugin 抽象基类、CrawlerJob 等）
│   │   ├── schemas.py           # Pydantic API Schema（请求/响应）
│   │   ├── task_manager.py      # 任务管理器（内存存储，asyncio.Lock）
│   │   ├── executor.py          # 异步任务执行器
│   │   ├── plugin_registry.py   # 爬虫插件注册中心
│   │   └── plugins/
│   │       └── zhihu_plugin.py  # 知乎热榜爬虫插件
│   ├── requirements.txt         # 含 FastAPI + 知乎爬虫全部依赖
│   └── Dockerfile
├── frontend/                    # Vue 3 前端
│   ├── src/
│   │   ├── App.vue              # 根组件（顶部导航栏）
│   │   ├── main.ts              # 应用入口
│   │   ├── api.ts               # API 调用封装
│   │   ├── types.ts             # TypeScript 类型定义
│   │   └── components/
│   │       ├── CrawlerSelector.vue  # 爬虫选择 + 任务提交流程
│   │       ├── DynamicForm.vue      # 动态参数表单（根据后端定义渲染）
│   │       └── JobStatusPanel.vue   # 任务状态轮询 + 文件下载
│   ├── nginx.conf               # Nginx 配置（静态文件 + /api 反向代理）
│   ├── vite.config.ts           # Vite 配置（开发代理到 127.0.0.1:8000）
│   └── Dockerfile               # 多阶段构建（Node 构建 + Nginx 运行）
├── zhihu/                       # 知乎爬虫源码（被后端插件复用）
│   └── src/
│       ├── crawler.py
│       ├── parser.py
│       ├── exporter.py
│       └── models.py
├── docker-compose.yml           # Docker Compose 编排（build context 为 CrawlerKit/）
└── README.md
```
