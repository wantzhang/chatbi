# Backend

## 环境
- Python ≥3.10
- 安装依赖：`pip install -r requirements.txt`

## 配置
- 复制 `.env.example` 为 `.env` 并按需填写：
  - DEEPSEEK_BASE_URL（含 /v1）
  - DEEPSEEK_API_KEY（可留空触发降级）
  - INDEX_DIR、ALLOWED_INGEST_ROOT

## 运行
- `uvicorn app.main:app --reload --port 8000`
- 健康检查：`GET /api/health`
- 聊天：`POST /api/chat`、流式：`POST /api/chat/stream`
- 入库：`POST /api/ingest/upload`、`POST /api/ingest/dir`
- 索引：`GET /api/index/status`、`POST /api/index/rebuild`
- 会话：`GET/POST/DELETE /api/sessions`、`POST /api/sessions/{id}/clear`
- 批量：`POST /api/batch`

## 无密钥降级
- 缺少 key 时自动使用 MockLLM 与 MockEmbeddings，接口保持可用。

## 可选依赖
- PDF 解析可选安装 `pypdf`，评估脚本需额外安装 `ragas`。
