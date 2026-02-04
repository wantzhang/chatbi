# Frontend

## 开发
- 安装 Node.js ≥ 18（建议使用 nvm-windows 或官方 MSI 安装），确保 `node -v` 与 `npm -v` 可用
- 安装依赖：`npm install`
- 启动：`npm run dev`（默认 5173 端口）

## 功能
- Chat 页面：流式渲染，模式选择（LLM/RAG/Agent/Structured），右侧控制面板参数可调
- KnowledgeBase 页面：目录导入与索引状态查看

## 配置
- 已配置 Vite 代理：前端对 `/api/*` 的请求将自动代理到 `http://127.0.0.1:8000`，无需修改代码
- 后端保持运行在 8000 端口；前端访问 `http://127.0.0.1:5173` 进行联调
