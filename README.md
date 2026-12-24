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

# Getting Started

## Requirements

- Git
- Python 3.13+
- Docker Desktop with Docker Compose
- An AI API key compatible with the AI endpoint configured in `ai/ai.py`

## 1. Clone the repository

```bash
git clone https://github.com/seriti123412342/Anatap.git
cd Anatap
```

## 2. Configure environment variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure your environment variables.

**Required setting:**

- `AI_API_KEY` — your AI provider API key.
- `BASE_URL` - your base_url with AI API key.

**Optional database settings:**

- `DB_HOST` — database host. Default: `127.0.0.1`.
- `DB_PORT` — database port. Default: `5432`.
- `DB_NAME` — database name. Default: `anatapp`.
- `DB_USER` — database username. Default: `anatapp`.
- `DB_PASSWORD` — database password.

You only need to provide `AI_API_KEY` if you want to use the default database configuration. All other settings can be customized if needed.

### Configuration Example

Create a `.env` file in the project root directory and configure your environment variables in the following order:

1. Set your `AI_API_KEY`.
2. Set your `BASE_URL` to the base URL of your AI provider's API.
3. Configure the database settings if you don't want to use the default values.

Your `.env` file should look like this:

```env
AI_API_KEY=your_ai_api_key
DB_HOST=127.0.0.1
DB_PORT=5432
DB_NAME=anatapp
DB_USER=anatapp
DB_PASSWORD=your_database_password
BASE_URL=https://your-ai-provider.com/v1
```

**Important:** Replace the example API key, base URL, and database password with your actual values. Make sure the database credentials match your PostgreSQL configuration.

If you use the default database configuration, you only need to provide `AI_API_KEY` and `BASE_URL`.

## 3. Start PostgreSQL

Make sure Docker Desktop is running.

Start the PostgreSQL container:

```powershell
docker compose up -d db
docker compose up -d --build
```



Wait until PostgreSQL reports a `healthy` status.

## 4. Create a Python virtual environment

Create the virtual environment:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again:

```powershell
.\venv\Scripts\Activate.ps1
```

## 5. Install dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install project dependencies:

```powershell
pip install -r requirements.txt
```

## 6. Run Anatapp

Start the FastAPI server:

```powershell
uvicorn main:app --host 127.0.0.1 --port 8000
```

When startup is complete, open the API documentation:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

You can now interact with Anatapp through the API.
Creating Your First Entity

To create your first monitoring entity, use the create_entity endpoint.

Fill in the following fields:

text — describe what information you want to monitor. For example: "Track the price of this product".

url — provide the URL of the webpage containing the information you want to track.

title — enter a name for your entity. For example: "iPhone 16 Price".

Example

{
  "text": "Track the price of this product",
  "url": "https://example.com/product",
  "title": "iPhone 16 Price"
}

Anatapp will analyze the webpage, generate extraction instructions using AI, and create an entity for monitoring the requested information.

## Stopping Anatapp

Stop the FastAPI server by pressing `Ctrl + C` in its terminal.

Stop the PostgreSQL container:

```powershell
docker compose down
```

Your PostgreSQL data is stored in a Docker volume and will be preserved when containers are stopped.

To start PostgreSQL again:

```powershell
docker compose up -d db
```

# Database Configuration

PostgreSQL runs inside Docker, while FastAPI runs locally on your machine.

The application connects to PostgreSQL through the published host port.

Default configuration:

| Setting | Default value |
|---|---|
| Database host | `127.0.0.1` |
| Database port | `5432` |
| Database name | `anatapp` |
| Database user | `anatapp` |
| Database password | Configured in `.env` |

The database is initialized automatically by Docker when its data volume is created for the first time.

**Important:** Changing database credentials in `.env` does not automatically update credentials inside an already initialized PostgreSQL volume.

# Docker Commands

Check container status:

```powershell
docker compose ps
```

View PostgreSQL logs:

```powershell
docker compose logs -f db
```

Stop containers:

```powershell
docker compose down
```

Start PostgreSQL:

```powershell
docker compose up -d db
```

**Database persistence:** PostgreSQL data is stored in the `postgres_data` Docker volume.

Do not run `docker compose down -v` unless you intentionally want to delete the database volume and all data stored in it.

# Troubleshooting

### PostgreSQL connection refused

Make sure Docker Desktop is running and PostgreSQL is healthy:

```powershell
docker compose ps
```

Check that `DB_HOST` and `DB_PORT` in `.env` match the host and published port configured in `compose.yaml`.

### Password authentication failed

Check that `DB_USER`, `DB_PASSWORD`, and `DB_NAME` match the credentials used when the PostgreSQL volume was initially created.

### Port 8000 is already in use

Another application may already be using port `8000`.

You can start Anatapp on another port:

```powershell
uvicorn main:app --host 127.0.0.1 --port 8001
```

Then open:

http://127.0.0.1:8001/docs

### AI requests fail

Check that:

- `AI_API_KEY` is present in `.env`.
- Your API key is valid.
- Your AI provider supports the configured endpoint and model.

The AI endpoint and model are configured in `ai/ai.py`.

# Project Structure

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

# Project Vision

The goal of Anatapp is to make website data monitoring accessible to everyone.

Developers can use it as a flexible data extraction tool, while businesses and marketers can monitor prices, availability, and market changes without manually writing parsing scripts.

**One URL. One prompt. Any data worth monitoring.**

# License

This project is licensed under the MIT License. See `LICENSE` for details.