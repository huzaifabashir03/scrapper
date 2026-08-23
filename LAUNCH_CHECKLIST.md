# Launch Checklist

Complete these steps in order for a production launch.

## 1. Prepare PostgreSQL

- Create a free project on Supabase or Neon.
- Copy its connection string into the production `DATABASE_URL`.
- Use the async SQLAlchemy scheme: `postgresql+asyncpg://...`.
- Confirm the database is reachable from the deployment host.

From `backend/`, generate and apply the first schema migration:

```powershell
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

Review the generated migration before applying it. Commit the migration file to the repository.

## 2. Deploy FastAPI

Deploy the included [Render configuration](render.yaml), or build [backend/Dockerfile](backend/Dockerfile) with Docker. Set these production variables in the host dashboard:

- `DATABASE_URL`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`
- `PIPELINE_SECRET_KEY`
- `RSS_FEEDS`

Verify the backend before continuing:

```powershell
curl https://YOUR-FASTAPI-URL/health
```

Expected response:

```json
{ "status": "ok" }
```

## 3. Deploy Next.js

Import the repository into Vercel with the project root set to `frontend/`. Set this variable for Production, Preview, and Development:

```text
NEXT_PUBLIC_FASTAPI_URL=https://YOUR-FASTAPI-URL
```

Deploy from `frontend/` when using the CLI:

```powershell
npm install
npx vercel login
npx vercel --prod
```

Open the deployed site and confirm the jobs endpoint is reachable and the listing page renders.

## 4. Run the initial pipeline

Use either option:

- Open GitHub Actions, select **Run scraper pipeline**, and choose **Run workflow**.
- Trigger the API directly:

```powershell
curl --fail-with-body --request POST `
  "https://YOUR-FASTAPI-URL/api/v1/pipeline/run" `
  --header "X-API-KEY: YOUR-PIPELINE-SECRET-KEY"
```

Confirm that the response reports fetched and inserted jobs, then verify that new jobs appear in the frontend and the expected Telegram alerts arrive. Do not place the secret key in source control or workflow YAML; use the GitHub Repository Secrets `FASTAPI_URL` and `PIPELINE_SECRET_KEY`.
