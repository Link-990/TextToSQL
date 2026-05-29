# Text2SQL Agent — 自然语言转 SQL 智能体

基于多智能体架构的 Text2SQL 全栈应用。用户输入自然语言问题，系统自动生成 SQL、查询 MySQL 数据库并返回结构化答案。

## 功能特性

- 多智能体 Pipeline：Schema Linking → Query Plan → SQL Generation → Correction → Answer Generation
- DeepSeek 大模型驱动，兼容 OpenAI 协议
- FastAPI 后端，支持 JWT 认证与 Redis 缓存
- React + Vite 前端，对话式交互界面
- MySQL 电商数据库（含 Schema 和种子数据）
- SQL 安全守卫（防注入、只读校验）
- 多轮对话记忆与会话管理

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.11+、FastAPI、LangChain、SQLAlchemy |
| 前端 | React 18、Vite、Lucide Icons |
| 数据库 | MySQL 8.x |
| 缓存 | Redis |
| LLM | DeepSeek（OpenAI 兼容接口） |

## 项目结构

```text
.
├── backend/
│   ├── app/
│   │   ├── agents/       # 多智能体（Schema Linking、SQL生成、纠错等）
│   │   ├── prompts/      # Prompt 模板
│   │   ├── pipeline/     # Pipeline 编排与状态管理
│   │   ├── auth/         # JWT 认证
│   │   ├── cache/        # Redis 缓存
│   │   ├── config/       # 配置管理
│   │   ├── db/           # 数据库连接
│   │   ├── llm/          # LLM 客户端
│   │   ├── memory/       # 对话记忆
│   │   ├── routers/      # API 路由
│   │   └── schemas/      # Pydantic 模型
│   ├── sql/              # MySQL 建表与种子数据
│   ├── tests/            # 单元测试、集成测试、评估测试
│   ├── .env.example      # 环境变量模板
│   └── requirements.txt
├── frontend-react/
│   ├── src/
│   │   ├── components/   # React 组件
│   │   ├── hooks/        # 自定义 Hooks
│   │   ├── services/     # API 调用
│   │   └── styles/       # 样式
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## 快速开始

### 环境要求

- Python 3.11+
- Node.js 18+
- MySQL 8.x
- Redis（可选，用于缓存）
- DeepSeek API Key

### 后端启动

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate   # Windows
pip install -r requirements.txt

cp .env.example .env
# 编辑 .env，填入你的 API Key 和数据库连接信息

mysql -u root -p < sql/init_schema.sql
mysql -u root -p ecommerce_db < sql/seed_data.sql

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端启动

```bash
cd frontend-react
npm install
npm run dev
```

前端运行在 `http://localhost:3000`，Vite 代理自动转发 `/api` 请求到后端。

### 运行测试

```bash
cd backend
pytest
```

## 架构设计

```text
用户输入 → Schema Linking → Query Plan → SQL Generation → SQL Guard → 执行查询
                                              ↓ (如果出错)
                                     Correction Plan → Correction SQL → 重新执行
                                              ↓
                                     Answer Generation → 返回自然语言答案
```

## 安全说明

- 所有密钥通过 `.env` 环境变量管理，不会提交到仓库
- SQL Guard 模块对生成的 SQL 进行安全校验（防 DROP/DELETE/UPDATE 等危险操作）
- JWT 认证保护 API 接口

## License

MIT
