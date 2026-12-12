# AI Agent 应用开发 12 周实战学习仓库

> **学习周期**：2026-11-27 至 2027-02-18（12 周，每日 5–6 小时，第 7 天轻复盘休整）
> **起点背景**：C 语言基础 → Python 工程化 → LLM API → RAG → Agent / MCP → 部署求职

## 目录结构

```text
D:\Antigravity\ai-agent-learning\
├── 12周学习计划与打卡追踪表.md   # 总路线图与每日打卡记录
├── week01-python-llm/          # Week 1：C转Python速通与异步LLM客户端
│   ├── day1_warmup.py          # Day 1：20行语法热身练习（含自动校验）
│   └── week1_llm_client.py     # Day 1：Pydantic校验 + DeepSeek API 调用模板
├── phase1-llm-backend/         # Week 2：FastAPI + SSE + SQLite 多会话后端
├── phase2-rag-system/          # Week 3-5：企业级可量化 RAG 知识库（项目一）
├── phase3-agent-mcp/           # Week 6-8：无框架Agent + MCP + LangGraph（项目二）
├── notes/                      # 每日复盘笔记与面试高频题库
│   └── day01.md
├── .env.example                # 环境变量配置模板
└── .venv/                      # 独立 Python 虚拟环境
```

## 快速启动（Windows PowerShell）

```powershell
# 1. 进入项目根目录
cd D:\Antigravity\ai-agent-learning

# 2. 激活虚拟环境（若遇权限红字，先执行下方注释里的 Set-ExecutionPolicy）
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1

# 3. 运行 Day 1 语法热身脚本
python week01-python-llm\day1_warmup.py

# 4. 无 API Key 先验证 Pydantic 强类型校验
python week01-python-llm\week1_llm_client.py

# 5. 设置临时 API Key 跑通完整 DeepSeek 大模型调用
$env:LLM_API_KEY="YOUR_SECRET_HERE"
python week01-python-llm\week1_llm_client.py
```
