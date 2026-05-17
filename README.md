# Distributed Job Queue with FastAPI, Redis, and Celery

This is a small beginner-friendly project that shows how an API can send slow work to a background worker.

## What each part does

- **FastAPI** receives HTTP requests.
- **Redis** acts as the message broker and result store.
- **Celery** runs background jobs outside the API process.

When you create a job, FastAPI puts a message in Redis. A Celery worker picks it up, runs the task, and stores the result back in Redis.

## Project structure

```text
app/
  main.py        FastAPI routes
  tasks.py       Celery background tasks
  celery_app.py  Celery setup
  config.py      App settings
requirements.txt
.env.example
```

## Setup

Create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Start Redis without Docker

Celery needs Redis running before you start the API and worker.

Use whichever option matches your machine:

### Option 1: Redis is already installed

Start Redis in a terminal:

```powershell
redis-server
```

Open another terminal and check that Redis is responding:

```powershell
redis-cli ping
```

If it prints this, Redis is working:

```text
PONG
```

### Option 2: Use WSL on Windows

If you use Ubuntu through WSL, start Redis inside your WSL terminal:

```bash
sudo service redis-server start
redis-cli ping
```

You should see:

```text
PONG
```

Then keep using PowerShell for the FastAPI and Celery commands below.

### Option 3: Use a hosted Redis URL

If you are using Redis from another machine or a hosted provider, create a `.env` file:

```powershell
Copy-Item .env.example .env
```

Then edit `.env` and replace the value:

```text
REDIS_URL=redis://your-redis-host:6379/0
```

For local Redis, the default is already:

```text
REDIS_URL=redis://localhost:6379/0
```

## Run the app

Open one terminal for the API:

```powershell
uvicorn app.main:app --reload
```

Open a second terminal for the Celery worker:

```powershell
celery -A app.celery_app.celery_app worker --loglevel=info --pool=solo
```

The `--pool=solo` option is useful on Windows. On macOS or Linux you can usually omit it.

## Try it

Create a job:

```powershell
curl -X POST http://127.0.0.1:8000/jobs `
  -H "Content-Type: application/json" `
  -d "{\"seconds\": 5, \"message\": \"My first background job\"}"
```

You will get a response like:

```json
{
  "job_id": "some-generated-id",
  "status_url": "/jobs/some-generated-id"
}
```

Check the status:

```powershell
curl http://127.0.0.1:8000/jobs/some-generated-id
```

At first it may say `pending` or `started`. After the worker finishes, it will say `success` and include the result.

## Beginner mental model

Think of the system like a restaurant:

1. FastAPI is the cashier taking orders.
2. Redis is the order board.
3. Celery is the kitchen staff doing the cooking.
4. The job ID is your receipt number.

The cashier should not cook the meal. It should quickly write down the order and move on to the next customer. That is why a queue is useful.
