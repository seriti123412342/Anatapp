# Anatapp

**Universal AI-powered Data Monitoring Platform**

Anatapp is an AI-powered platform for monitoring data from websites. It allows users to track almost any information available on a web page by simply providing a URL and describing what they want to monitor.

No need to manually write parsing scripts or understand HTML and CSS selectors. Anatapp uses AI to interpret user instructions, identify the required data, and automatically extract it.

## Overview

Anatapp is designed for both technical and non-technical users.

All you need to get started is:

1. **URL** — a link to the web page you want to monitor.
2. **Prompt** — a description of the information you want to extract and track.
3. **Title** — a convenient name for your monitoring task.

Anatapp analyzes the provided information, generates an extraction guide, and starts collecting data.

## Use Cases

### For Developers
- Extract structured data from websites.
- Monitor changes in website content.
- Automate data collection.
- Track information without manually creating parsing scripts.

### For Businesses and Marketers
- Monitor competitor prices.
- Track product availability.
- Analyze changes in product descriptions.
- Monitor market offers and competitor activity.
- Track prices across multiple online stores.

### For Everyday Users
- Track publicly available information on websites.
- Monitor changes in selected page elements.
- Keep a history of collected data.

## Core Features

- **AI-powered extraction** — automatically interprets user instructions and identifies the required data.
- **Universal monitoring** — track different types of information from different websites.
- **Historical data** — store snapshots of extracted values over time.
- **Change detection** — compare new data with previous snapshots.
- **Automatic parser recovery** — regenerate extraction instructions when website structures change.
- **Custom monitoring tasks** — define what to track using natural language.

## How It Works

1. User submits a URL, prompt, and title.
2. AI analyzes the page and generates an extraction guide.
3. Anatapp extracts the requested information.
4. Collected data is stored in PostgreSQL.
5. On subsequent updates, new values are compared with previous snapshots.
6. Changes are identified and made available to the user.

## Tech Stack

- **Python** — main programming language.
- **FastAPI** — backend framework.
- **SQLAlchemy** — database ORM.
- **PostgreSQL** — relational database.
- **Alembic** — database migrations.
- **Playwright / Patchright** — browser automation and page interaction.
- **AI API** — natural-language interpretation and extraction guide generation.
- **Docker** — containerization and deployment.

## Getting Started

### Prerequisites

Before running Anatapp, make sure you have:

- Git
- Docker Desktop with Docker Compose
- An API key from a supported AI provider

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
cd Anatapp
```

### 2. Configure Environment Variables

Create a `.env` file in the project root.

Example:

```env
DATABASE_URL=postgresql+asyncpg://USER:PASSWORD@db:5432/analyze_startapp
AI_API_KEY=your_api_key
```

Replace the placeholder values with your actual configuration.

**Important:** When running the application through Docker Compose, use the PostgreSQL service name (for example, `db`) as the database host, not `localhost`.

Never commit your real `.env` file or API keys to GitHub. Use `.env.example` to document required variables without exposing secrets.

### 3. Build and Start the Application

```bash
docker compose up --build -d
```

### 4. Apply Database Migrations

```bash
docker compose exec server alembic upgrade head
```

If your Docker Compose application service has a different name, replace `server` with its actual service name.

### 5. Access the API

Once the application is running, open:

- **API documentation:** http://127.0.0.1:8000/docs
- **Alternative API documentation:** http://127.0.0.1:8000/redoc

### Useful Docker Commands

View application logs:

```bash
docker compose logs -f server
```

Stop the application:

```bash
docker compose down
```

Rebuild the application:

```bash
docker compose up --build -d
```

## Local Development

You can also run the application locally without Dockerizing the FastAPI server.

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your `.env` file with a database URL pointing to your locally accessible PostgreSQL instance.

Run database migrations:

```bash
alembic upgrade head
```

Start the development server:

```bash
uvicorn main:app --reload
```

## API Reference

Anatapp provides an HTTP API for managing monitoring tasks and working with collected data.

Interactive API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

Use Swagger UI to explore available endpoints, inspect request schemas, and test API methods.

## Project Structure

The project is organized around API endpoints, database models, configuration, and data extraction logic.

*The exact structure may vary as the project develops.*

```text
Anatapp/
├── main.py
├── endpoints.py
├── db.py
├── config.py
├── models/
├── migrations/
├── requirements.txt
├── docker-compose.yml
├── Dockerfile
├── .env.example
└── README.md
```

## Project Vision

The goal of Anatapp is to make website data monitoring accessible to everyone.

Developers should be able to use it as a flexible data extraction tool, while business owners and marketers should be able to monitor prices, availability, and market changes without writing a single line of code.

**One URL. One prompt. Any data worth monitoring.**

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.