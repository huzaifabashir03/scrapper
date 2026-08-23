# Production Deployment

## 1. Free PostgreSQL

Create a project on [Supabase](https://supabase.com/) or a database on [Neon](https://neon.tech/). Copy the provider's pooled or direct PostgreSQL connection string into `backend/.env` as `DATABASE_URL`.

The application uses SQLAlchemy's async PostgreSQL driver, so the URL must use the `postgresql+asyncpg://` scheme. If the provider gives `postgresql://`, change only the scheme:

```text
postgresql+asyncpg://USER:PASSWORD@HOST:5432/DATABASE
```

## 2. Run migrations

From the `backend/` directory, with the backend dependencies installed and `DATABASE_URL` available:

```powershell
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

Review the generated file in `app/db/migrations/versions/` before applying it. Commit migration files to source control. Use `alembic downgrade -1` only when intentionally reverting a deployment.

## 3. Deploy FastAPI on Render

Create a Render Web Service from the repository and use the included `render.yaml`, or configure these values manually:

- Runtime: Docker
- Dockerfile: `backend/Dockerfile`
- Docker context: `backend`
- Health check: `/health`

Set `DATABASE_URL`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `PIPELINE_SECRET_KEY`, and `RSS_FEEDS` in Render's environment settings. Run the migration command once against the production database before enabling the scheduled workflow.

## 4. Deploy Next.js on Vercel

From the `frontend/` directory:

```powershell
npm install -g vercel
vercel login
vercel
vercel --prod
```

In Vercel Project Settings, add this variable for Production, Preview, and Development:

```text
NEXT_PUBLIC_FASTAPI_URL=https://your-render-service.onrender.com
```

The frontend API client uses this value for browser requests and also accepts `FASTAPI_URL` for server-only deployments.
