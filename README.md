# Anatapp

**Universal AI-Powered Data Monitoring Platform**

Anatapp is an AI-powered platform that automatically extracts and monitors information from websites.

Simply provide a URL, describe what you want to track, and let AI generate the extraction instructions. Anatapp handles the rest: data collection, historical snapshots, change detection, and parser recovery.

No need to manually write parsing scripts or CSS selectors.

## Features

- **AI-powered extraction** — converts natural-language instructions into structured extraction rules.
- **Automated monitoring** — periodically collects the information you want to track.
- **Universal data monitoring** — monitor different types of information across websites.
- **Historical data** — stores snapshots of collected values in PostgreSQL.
- **Automatic change detection** — compares new data with previous snapshots and identifies changes.
- **Parser recovery** — detects when extraction rules stop working and uses AI to regenerate them.
- **Custom monitoring tasks** — choose exactly what information to track using a natural-language prompt.

## Demo

![Anatapp Demo](assets/demo.gif)

## Who Is Anatapp For?

### Developers
- Extract structured data from websites.
- Monitor changes in website content.
- Automate data collection.
- Avoid writing and maintaining parsing scripts manually.

### Businesses and Marketers
- Monitor competitor prices.
- Track product availability.
- Analyze changes in product descriptions.
- Monitor market offers.

### Everyday Users
- Track publicly available website information.
- Monitor selected page data.
- Keep a history of collected values.

## How It Works

1. **Create a monitoring entity** — provide a URL, a prompt describing what to track, and a title.
2. **AI analyzes the website** — generates extraction instructions based on the requested information.
3. **Automatic data extraction** — Anatapp collects the requested information using the generated instructions.
4. **Data storage** — extracted values are saved in PostgreSQL as historical snapshots.
5. **Change detection** — new snapshots are compared with previous data to identify changes.
6. **Parser recovery** — when a website changes and extraction instructions stop working, AI can regenerate them.
7. **Monitor results** — inspect collected data and detected changes through the API.

Once a monitoring entity is created, Anatapp handles the configured monitoring workflow automatically. You don't need to manually recreate extraction instructions every time you want to collect new data.

## Tech Stack

- Python 3.13
- FastAPI
- SQLAlchemy (async)
- PostgreSQL
- Alembic
- Playwright / Patchright
- SeleniumBase CDP
- AI API
- Docker Compose

# Getting Started

## Requirements

- Git
- Docker Desktop with Docker Compose
- An AI API key compatible with the provider configured in `ai/ai.py`

## 1. Clone the Repository

```bash
git clone https://github.com/seriti123412342/Anatapp.git
cd Anatapp
```

## 2. Configure Environment Variables

Create your environment file from the example:

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

Open `.env` and configure your settings.

### Environment Variables

| Variable | Description |
|---|---|
| `AI_API_KEY` | API key for your AI provider |
| `BASE_URL` | Base URL of your AI provider |
| `DB_NAME` | PostgreSQL database name |
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL user's password |
| `DB_HOST` | Database hostname |
| `DB_PORT` | Database port |

### Configuration Example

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

`POSTGRES_USER`, `POSTGRES_PASSWORD`, and `DB_NAME` are also used by the PostgreSQL image to initialize the database on its first start.

**Important:** Use a strong, unique database password. Never commit your `.env` file to Git.

## 3. Start Anatapp

Make sure Docker Desktop is running.

Run the following command from the project root:

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d --build
```

Docker Compose will:

- Download the PostgreSQL image.
- Create and initialize the PostgreSQL database.
- Build the Anatapp application image.
- Start the database and application containers.
- Wait for PostgreSQL to become healthy before starting the application, if the Compose health check dependency is configured.

You don't need to install PostgreSQL or create its database manually.

## 4. Apply Database Migrations

After the containers have started, run:

```powershell
docker compose --env-file .env -f docker/docker-compose.yml exec app alembic upgrade head
```

This creates or updates the database tables according to the project's migration history.

Run this command after the first installation and whenever you introduce new database migrations.

## 5. Verify the Installation

Check container status:

```powershell
docker compose --env-file .env -f docker/docker-compose.yml ps
```

Open the API documentation:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

You can now interact with Anatapp through the API.

# Creating Your First Entity

To create a monitoring entity, use the `create_entity` endpoint.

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

Anatapp will:

1. Analyze the provided webpage.
2. Generate extraction instructions using AI.
3. Create the monitoring entity.
4. Save the generated configuration.

After creation, the entity can be used by the monitoring workflow to collect and compare data automatically.

# Automated Monitoring

Anatapp is designed to minimize manual work after the initial setup.

For each monitoring entity, the application can:

- Collect the requested information.
- Save new data snapshots.
- Compare current values with previous values.
- Detect changes.
- Keep historical records.
- Regenerate extraction instructions when the website structure changes.

The monitoring process is managed by the application through its API and configured execution workflow.

**One URL. One prompt. Automated data monitoring.**

# Docker Commands

Run all commands from the project root.

### Check Container Status

```powershell
docker compose --env-file .env -f docker/docker-compose.yml ps
```

### View Application Logs

```powershell
docker compose --env-file .env -f docker/docker-compose.yml logs -f app
```

### View PostgreSQL Logs

```powershell
docker compose --env-file .env -f docker/docker-compose.yml logs -f db
```

### Restart Anatapp

```powershell
docker compose --env-file .env -f docker/docker-compose.yml restart
```

### Stop Anatapp

```powershell
docker compose --env-file .env -f docker/docker-compose.yml down
```

Stopping containers does not delete database data.

### Start Anatapp Again

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d
```

### Rebuild the Application

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d --build
```

### Delete Containers and Database Data

```powershell
docker compose --env-file .env -f docker/docker-compose.yml down -v
```

**Warning:** The `-v` option deletes the PostgreSQL data volume and all stored data. The next startup will initialize a new database, and you will need to apply migrations again.

# Database Configuration

PostgreSQL runs inside Docker alongside the Anatapp application.

The application connects to PostgreSQL using the Docker Compose service hostname.

| Setting | Default value |
|---|---|
| Database host | `db` |
| Database port | `5432` |
| Database name | From `DB_NAME` |
| Database user | From `POSTGRES_USER` |
| Database password | From `POSTGRES_PASSWORD` |

PostgreSQL data is stored in a persistent Docker volume.

**Important:** Changing `POSTGRES_USER`, `POSTGRES_PASSWORD`, or `DB_NAME` after the database has already been initialized does not automatically update existing database credentials.

To initialize a completely new database, remove the existing database volume with `docker compose down -v`. This permanently deletes its data.

# Troubleshooting

### PostgreSQL Connection Refused

Check container status:

```powershell
docker compose --env-file .env -f docker/docker-compose.yml ps
```

Make sure PostgreSQL has a `healthy` status.

Verify that `DB_HOST=db` is used when the application runs inside Docker.

### API Returns "relation ... does not exist"

Database migrations haven't been applied. Run:

```powershell
docker compose --env-file .env -f docker/docker-compose.yml exec app alembic upgrade head
```

### Password Authentication Failed

Check that the following variables match the credentials used during the initial PostgreSQL initialization:

- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `DB_NAME`

Remember that changing `.env` does not update an existing PostgreSQL volume.

### Port 8000 Is Already in Use

Another application may already be using port `8000`.

Change the host-side port mapping in `docker/docker-compose.yml`, for example:

```yaml
ports:
  - "8001:8000"
```

Then open:

http://localhost:8001/docs

### AI Requests Fail

Check that:

- `AI_API_KEY` is present in `.env`.
- Your API key is valid.
- `BASE_URL` points to the correct AI API endpoint.
- Your provider supports the configured model.

The AI endpoint and model are configured in `ai/ai.py`.

### Website Extraction Fails

Some websites may block automated requests, require authentication, or return incomplete content.

Check the application logs and verify that the target webpage is publicly accessible.

# Project Vision

The goal of Anatapp is to make website data monitoring accessible to everyone.

Developers can use it as a flexible data extraction tool, while businesses and marketers can monitor prices, availability, and market changes without manually writing or maintaining parsing scripts.

Anatapp combines AI-powered extraction, automated monitoring, historical data, and parser recovery into one platform.

**One URL. One prompt. Any data worth monitoring.**

# License

This project is licensed under the MIT License. See `LICENSE` for details.