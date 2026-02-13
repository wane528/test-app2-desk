# 财务咨询师年报对比分析系统 - 本地开发指南

## 快速启动

### 方式一：一键启动（推荐）

双击 `start-dev.bat` 或运行：
```powershell
powershell -ExecutionPolicy Bypass -File start-dev.ps1
```

### 方式二：手动启动

#### 1. 环境配置

```bash
# 复制环境变量模板
copy .env.example .env.local
```

编辑 `.env.local`，配置以下内容：
- `DATABASE_URL`: PostgreSQL 连接地址
- `REDIS_URL`: Redis 连接地址
- `DEEPSEEK_API_KEY`: 你的 DeepSeek API Key

#### 2. 启动后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 3. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

## 访问地址

- 前端：http://localhost:5173
- 后端 API：http://localhost:8000
- API 文档：http://localhost:8000/docs

## 停止服务

双击 `stop-dev.bat` 或运行：
```powershell
powershell -ExecutionPolicy Bypass -File stop-dev.ps1
```

## 依赖服务

本地运行需要以下服务（可单独安装或使用 Docker）：

| 服务 | 用途 | 本地安装 |
|------|------|----------|
| PostgreSQL 15+ | 数据库 | https://www.postgresql.org/download/ |
| Redis 7+ | 缓存 | https://redis.io/download |
| MinIO 7+ | 文件存储（可选） | https://min.io/download |

### 简化配置（无 MinIO）

本项目已支持使用本地文件存储替代 MinIO。配置 `.env.local`：
```
USE_MINIO=false
UPLOAD_DIR=./uploads
```

## 端口占用

- 8000: 后端 API
- 5173: 前端开发服务器
- 5432: PostgreSQL
- 6379: Redis
- 9000: MinIO（可选）
- 9200: Elasticsearch（可选）

## 常见问题

### 1. Python 命令找不到

确保 Python 3.11+ 已安装并添加到 PATH 环境变量。

### 2. PostgreSQL 连接失败

确保 PostgreSQL 服务已启动，且 `DATABASE_URL` 配置正确。

### 3. 端口被占用

修改 `backend/.env.local` 中的端口配置，或关闭占用端口的服务。

### 4. DeepSeek API 报错

确保 `.env.local` 中的 `DEEPSEEK_API_KEY` 配置正确且有可用额度。