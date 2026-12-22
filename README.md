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

## Use Cases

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

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- Alembic
- Playwright / Patchright
- AI API
- Docker

## Getting Started

### Requirements

- Git
- Docker Desktop with Docker Compose
- An AI API key compatible with the AI endpoint configured in `ai/ai.py`

### 1. Clone the repository

```bash
git clone https://github.com/seriti123412342/Anatapp.git
cd Anatapp
```

### 2. Create your environment file

Copy `.env.example` to `.env`.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

Open `.env` and enter your AI API key:

```env
AI_API_KEY=your_ai_api_key_here
```

You only need to provide the AI API key.

PostgreSQL database name, username, password, and internal connection settings are configured automatically by Docker Compose. You do not need to install or configure PostgreSQL separately.

Do not commit `.env` or share your API key.

### 3. Build and start Anatapp

Run:

```bash
docker compose up --build -d
```

Docker Compose will:

1. Build the Anatapp application image.
2. Create a PostgreSQL container.
3. Initialize the database and database user.
4. Create persistent storage for PostgreSQL.
5. Wait until PostgreSQL is healthy.
6. Start the FastAPI application.

### 4. Open the API

After the containers have started, open:

**Swagger UI:** http://127.0.0.1:8000/docs

**ReDoc:** http://127.0.0.1:8000/redoc

## Docker Commands

View application logs:

```bash
docker compose logs -f server
```

View database logs:

```bash
docker compose logs -f db
```

Check container status:

```bash
docker compose ps
```

Stop the application:

```bash
docker compose down
```

Start it again:

```bash
docker compose up -d
```

Rebuild the application after changing source code:

```bash
docker compose up --build -d
```

**Database persistence:** PostgreSQL data is stored in the `postgres_data` Docker volume. Running `docker compose down` does not delete this data.

Do not run `docker compose down -v` unless you intentionally want to delete the database volume and all data stored in it.

## Database Configuration

PostgreSQL runs inside the Docker Compose network.

The application connects to the database using the service hostname `db` and internal port `5432`.

The default internal configuration is:

| Setting | Value |
|---|---|
| Database | `anatapp` |
| User | `anatapp` |
| Host inside Docker | `db` |
| Port inside Docker | `5432` |
| Password | Automatically configured |

The database port is not published to the host machine. The database is intended to be accessed by the Anatapp container.

You can optionally override the default internal password by setting `ANATAPP_DB_PASSWORD` in `.env`. This is not required for the standard local setup.

## Troubleshooting

### Application does not start

Check the application logs:

```bash
docker compose logs --tail=100 server
```

### PostgreSQL is not ready

Check the database logs:

```bash
docker compose logs --tail=100 db
```

Check service status:

```bash
docker compose ps
```

The application waits for PostgreSQL to pass its health check before starting.

### Port 8000 is already in use

Another application may already be using port `8000`.

Change the host-side port mapping in `compose.yaml`, for example:

```yaml
ports:
  - "127.0.0.1:8001:8000"
```

Then open:

http://127.0.0.1:8001/docs

### AI requests fail

Check that:

- `AI_API_KEY` is present in `.env`.
- The key is valid.
- The configured AI API endpoint supports the model used by Anatapp.

The AI endpoint and model are configured in `ai/ai.py`.

## Project Structure

```text
Anatapp/
├── ai/
│   └── ai.py
├── alembic/
│   ├── versions/
│   └── env.py
├── main.py
├── endpoints.py
├── services.py
├── models.py
├── schemas.py
├── db.py
├── config.py
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .env.example
└── README.md
```

## Project Vision

The goal of Anatapp is to make website data monitoring accessible to everyone.

Developers can use it as a flexible data extraction tool, while businesses and marketers can monitor prices, availability, and market changes without manually writing parsing scripts.

**One URL. One prompt. Any data worth monitoring.**

## License

This project is licensed under the MIT License. See `LICENSE` for details.