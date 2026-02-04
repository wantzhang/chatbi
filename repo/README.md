# Local ChatBI (LangChain + DeepSeek)

## 概览
- 基于 FastAPI + LangChain 0.2/0.3 后端与 React + Vite 前端的本地 ChatBI。
- 支持 DeepSeek（OpenAI 兼容），无密钥自动降级到 Mock，SSE 流式渲染，RAG、Agent、结构化输出。

## 运行
- 后端：
  - 进入 `repo/backend`，`pip install -r requirements.txt`
  - 复制 `.env.example` 为 `.env` 并配置可选 key 与目录
  - 启动：`uvicorn app.main:app --reload --port 8000`
- 前端：
  - 进入 `repo/frontend`，`npm install`，`npm run dev`

## Demo 数据
- 将 `repo/docs/demo.md` 放入允许导入目录（默认 `backend/.env` 中的 `ALLOWED_INGEST_ROOT`），通过前端或接口导入并构建索引。

## 常见问题
- 无密钥可正常演示；有密钥时启用 DeepSeek 流式与检索。
- 如遇 CORS 问题，确保前后端端口与跨域设置正确。

## 文档
- 代码导读与学习笔记：`repo/docs/项目代码导读.md`
- 端到端调用链图：`repo/docs/调用链图.md`
