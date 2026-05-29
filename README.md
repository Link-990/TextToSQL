# Text2SQL Agent

Text2SQL Agent is a full-stack conversational application that converts natural
language questions into SQL, queries a MySQL database, and returns both a natural
language answer and the generated SQL result.

The repository contains the backend API and the React frontend. Local secrets,
virtual environments, installed dependencies, and tutorial notes are excluded
from the public repository.

## Features

This project includes the core pieces needed to run a Text2SQL demo locally.

- FastAPI backend with a multi-agent Text2SQL pipeline.
- DeepSeek-compatible OpenAI protocol integration through LangChain.
- MySQL schema, seed data, query execution, and conversation history.
- Optional JWT authentication and Redis cache modules.
- React and Vite frontend for chat-based SQL querying.

## Project structure

The project keeps the backend and frontend in separate directories.

```text
.
├── backend/
│   ├── app/                  # FastAPI application code
│   ├── sql/                  # MySQL schema and seed data
│   ├── tests/                # Unit, integration, and evaluation tests
│   ├── .env.example          # Environment variable template
│   └── requirements.txt      # Python dependencies
├── frontend-react/
│   ├── src/                  # React application source
│   ├── package.json          # Frontend dependencies and scripts
│   └── vite.config.js        # Vite dev server and API proxy
└── README.md
```

## Requirements

Install these tools before you run the project.

- Python 3.11 or later.
- Node.js 18 or later.
- MySQL 8.x.
- Redis, if you enable caching.
- A DeepSeek API key.

## Backend setup

Run the backend from the `backend` directory.

1. Create and activate a virtual environment.

   ```bash
   cd backend
   python -m venv .venv
   source .venv/Scripts/activate
   ```

2. Install Python dependencies.

   ```bash
   pip install -r requirements.txt
   ```

3. Create your local environment file.

   ```bash
   cp .env.example .env
   ```

4. Edit `.env` and set your local values.

   ```env
   DEEPSEEK_API_KEY=your_deepseek_api_key
   DATABASE_URL=mysql+pymysql://username:password@localhost:3306/ecommerce_db?charset=utf8mb4
   JWT_SECRET=replace_with_a_long_random_secret
   ```

5. Initialize the MySQL database.

   ```bash
   mysql -u username -p < sql/init_schema.sql
   mysql -u username -p ecommerce_db < sql/seed_data.sql
   ```

6. Start the API server.

   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

The API runs at `http://localhost:8000`.

## Frontend setup

Run the frontend from the `frontend-react` directory.

1. Install dependencies.

   ```bash
   cd frontend-react
   npm install
   ```

2. Start the Vite development server.

   ```bash
   npm run dev
   ```

The frontend runs at `http://localhost:3000`. The Vite proxy forwards `/api`
requests to `http://localhost:8000`.

## Tests

Use the backend test suite to verify the pipeline and utility modules.

```bash
cd backend
pytest
```

Some integration tests require a running MySQL database.

## Security notes

Do not commit local secrets or generated dependency folders.

- Keep real API keys only in `backend/.env`.
- Commit `backend/.env.example`, not `backend/.env`.
- Do not commit `backend/.venv` or `frontend-react/node_modules`.
- Rotate any API key that was previously saved in a local file before the
  repository is published.

## Next steps

Before publishing to GitHub, review the staged files and confirm that only the
backend code, frontend code, README, `.gitignore`, and safe example config files
are included.
