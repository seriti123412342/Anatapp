# Anatapp

**Universal AI-powered Data Monitoring Platform**

Anatapp is an AI-powered platform for monitoring information from websites. Provide a URL, describe what you want to track, and let AI generate the extraction instructions.

You don't need to manually write parsing scripts or CSS selectors.

## Features

- **AI-powered extraction** — turns natural-language instructions into extraction rules.
- **Universal monitoring** — track different kinds of information across websites.
- **Historical data** — store snapshots of collected values.
- **Change detection** — compare new values with previous snapshots.
- **Parser recovery** — regenerate extraction instructions when a website changes.
- **Custom monitoring tasks** — choose what to track using a prompt.

## Demo

![Anatapp Demo](assets/demo.gif)

## Who Is Anatapp For?

### Developers
- Extract structured data from websites.
- Monitor changes in website content.
- Automate data collection.

### Businesses and marketers
- Monitor competitor prices.
- Track product availability.
- Analyze changes in product descriptions.
- Monitor market offers.

### Everyday users
- Track publicly available website information.
- Monitor selected page data.
- Keep a history of collected values.

## How It Works

1. Submit a URL, prompt, and title.
2. AI analyzes the page and generates an extraction guide.
3. Anatapp extracts the requested information.
4. Extracted data is saved in PostgreSQL.
5. New snapshots are compared with previous data.
6. Changes can be inspected through the API.

## Tech Stack

- Python 3.13
- FastAPI
- SQLAlchemy (async)
- PostgreSQL 15
- Alembic
- Playwright / Patchright
- AI API
- Docker Compose

# Getting Started

## Requirements

- Git
- Docker Desktop with Docker Compose
- An AI API key compatible with the provider configured in `ai/ai.py`

## 1. Clone the repository

```bash
git clone https://github.com/seriti123412342/Anatap.git
cd Anatap
```

## 2. Configure environment variables

Create your own environment file from the example:

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

Open `.env` and configure your settings.

### Environment variables

| Variable | Description |
|---|---|
| `AI_API_KEY` | API key for your AI provider |
| `BASE_URL` | Base URL of your AI provider |
| `DB_NAME` | PostgreSQL database name |
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL user's password |
| `DB_HOST` | Database hostname |
| `DB_PORT` | Database port |

### Configuration example

```env
# AI configuration
AI_API_KEY=your_ai_api_key
BASE_URL=https://your-ai-provider.com/v1

# PostgreSQL configuration
DB_NAME=anatapp
POSTGRES_USER=anatapp
POSTGRES_PASSWORD=replace_with_a_strong_password
DB_HOST=db
DB_PORT=5432
```

`POSTGRES_USER`, `POSTGRES_PASSWORD` and `DB_NAME` are also used by the PostgreSQL image to initialize the database on first start.

**Important:** Use a strong, unique database password. Never commit your `.env` file to Git.

## 3. Start Anatapp with Docker

Make sure Docker Desktop is running.

All Compose commands below are executed **from the project root**.

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d --build
```

Docker Compose will:

- Download the PostgreSQL image.
- Create a PostgreSQL container and initialize a new database with the user and database from your environment variables.
- Build the Anatapp application image.
- Start the application after PostgreSQL becomes healthy.

You do not need to create the PostgreSQL user manually.

### How database initialization works

The PostgreSQL Docker image uses the following variables during its first initialization:

- `POSTGRES_DB` — database name (taken from `DB_NAME`).
- `POSTGRES_USER` — database username.
- `POSTGRES_PASSWORD` — database password.

PostgreSQL initializes these credentials when its data directory is empty.

Changing credentials in `.env` does not automatically modify an existing PostgreSQL database or user.

## 4. Apply database migrations

After the application container has started, apply Alembic migrations:

```powershell
docker compose --env-file .env -f docker/docekr-compose.yml exec app alembic upgrade head
```

This creates the database tables according to the project's migration history. Do this **before** using the API — the app starts even if migrations haven't been applied yet, but API requests will fail with `relation ... does not exist` until migrations run.

On every subsequent start you don't need to do anything: Alembic applies only new migrations, and already applied ones are skipped.

## 5. Verify the installation

Check container status:

```powershell
docker compose --env-file .env -f docker/docekr-compose.yml ps
```

Open the API documentation:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

You can now interact with Anatapp through the API.

# Creating Your First Entity

To create your first monitoring entity, use the `create_entity` endpoint.

Provide the following fields:

- `text` — describe what information you want to monitor.
- `url` — URL of the webpage containing the information.
- `title` — name of your monitoring entity.

### Example

```json
{
  "text": "Track the price of this product",
  "url": "https://example.com/product",
  "title": "iPhone 16 Price"
}
```

Anatapp will analyze the webpage, generate extraction instructions using AI, and create an entity for monitoring the requested information.

# Docker Commands

Run these commands from the project root.

### Check container status

```powershell
docker compose --env-file .env -f docker/docker-compose.yml ps
```

### View application logs

```powershell
docker compose --env-file .env -f docker/docker-compose.yml logs -f app
```

### View PostgreSQL logs

```powershell
docker compose --env-file .env -f docker/docker-compose.yml logs -f db
```

### Stop Anatapp

```powershell
docker compose --env-file .env -f docker/docker-compose.yml down
```

Stopping containers does not delete database data.

### Start Anatapp again

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d
```

### Delete containers and database data

```powershell
docker compose --env-file .env -f docker/docker-compose.yml down -v
```

**Warning:** The `-v` option deletes the PostgreSQL data volume and all data stored in it. The next startup will initialize a new database, and you will need to re-run migrations (step 4).

# Database Configuration

PostgreSQL runs inside Docker alongside the Anatapp application.

The application connects to PostgreSQL using the Docker Compose service hostname.

| Setting | Default value |
|---|---|
| Database host | `db` |
| Database port | `5432` |
| Database name | from `DB_NAME` |
| Database user | from `POSTGRES_USER` |
| Database password | from `POSTGRES_PASSWORD` |

PostgreSQL data is stored in a persistent Docker volume.

**Important:** If you change `POSTGRES_USER`, `POSTGRES_PASSWORD`, or `DB_NAME` after the database has already been initialized, PostgreSQL will not automatically update the existing credentials.

To initialize a completely new database, remove the existing database volume with `docker compose down -v`. This permanently deletes its data.

# Troubleshooting

### PostgreSQL connection refused

Check that Docker Desktop is running:

```powershell
docker compose --env-file .env -f docker/docker-compose.yml ps
```

Make sure PostgreSQL has a `healthy` status.

Check that `DB_HOST=db` is used when the application runs inside Docker.

### API returns "relation ... does not exist"

Database migrations haven't been applied. Run:

```powershell
docker compose --env-file .env -f docker/docker-compose.yml exec app alembic upgrade head
```

### Password authentication failed

Check that the following variables match the credentials used during the initial PostgreSQL initialization:

- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `DB_NAME`

Remember that changing `.env` does not update an existing PostgreSQL volume.

### Port 8000 is already in use

Another application may already be using port `8000`.

Change the host-side port mapping in `docker/docker-compose.yml`, for example:

```yaml
ports:
  - "8001:8000"
```

Then open:

http://localhost:8001/docs

### AI requests fail

Check that:

- `AI_API_KEY` is present in `.env`.
- Your API key is valid.
- `BASE_URL` points to the correct AI API endpoint.
- Your provider supports the configured model.

The AI endpoint and model are configured in `ai/ai.py`.



# Project Vision

The goal of Anatapp is to make website data monitoring accessible to everyone.

Developers can use it as a flexible data extraction tool, while businesses and marketers can monitor prices, availability, and market changes without manually writing parsing scripts.

**One URL. One prompt. Any data worth monitoring.**

# License

This project is licensed under the MIT License. See `LICENSE` for details.
