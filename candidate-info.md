# Candidate Information

| Field | Value |
|-------|-------|
| **Name** | Amulya Sharma |
| **Role** | Senior Software Engineer |
| **Primary Technology Stack** | Python (FastAPI, SQLAlchemy, Alembic, Pydantic), React (TypeScript, Vite, TanStack Query), PostgreSQL, Docker Compose, GitHub Actions |
| **Primary AI Tool Used** | Cursor Agent |
| **Project Option Selected** | Support Ticket Management System |
| **Assessment Start Date** | 18 July 2026 |
| **Submission Date** | 29 July 2026 |

## Project Summary

Built **TicketFlow** — a production-ready support ticket management system delivered as a monorepo across 10 implementation phases. The application provides JWT-based authentication with role-based access control (admin, agent, user), full ticket CRUD with server-enforced state machine transitions, comments, search/filter/pagination, CSV export, and a responsive dashboard with dark mode and Kanban drag-and-drop.

The backend follows clean architecture (`routers → services → repositories → models`) with business rules centralized in the service layer. The frontend is a React SPA using shadcn/ui and Tailwind CSS. Infrastructure includes multi-stage Docker images (development and hardened production targets), Alembic migrations, GitHub Actions CI (lint, pytest with coverage gate, frontend tests/build, Docker build), and local dev tooling via a harness script and `./scripts/test-backend.sh`.

## Tools Used

| Category | Tools |
|----------|-------|
| **Languages** | Python 3.12, TypeScript |
| **Backend** | FastAPI, Pydantic, SQLAlchemy, Alembic, Uvicorn, Ruff |
| **Frontend** | React, Vite, Tailwind CSS, shadcn/ui, React Router, TanStack Query, Vitest |
| **Database** | PostgreSQL 16 |
| **Infrastructure** | Docker, Docker Compose, Nginx (production frontend) |
| **Testing** | pytest, Vitest |
| **CI/CD** | GitHub Actions |
| **Linting** | Ruff (Python), ESLint 9 (JS/TS) |
| **Version control** | Git, GitHub (`gh` CLI) |
| **IDE / AI** | Cursor Agent (rules, hooks, agent skills) |

## Setup Summary

1. **Clone and configure**
   ```bash
   git clone <repository-url>
   cd ticket-management
   cp .env.example .env
   # Edit .env — set passwords, SECRET_KEY, and ports as needed
   ```

2. **One-time dev setup**
   ```bash
   cp harness.example harness && chmod +x harness
   cp harness.config.example harness.config
   chmod +x scripts/lint.sh scripts/setup-githooks.sh
   ./scripts/setup-githooks.sh
   pip install ruff
   cd apps/frontend && npm install && cd ../..
   ```

3. **Run the stack (Docker — recommended)**
   ```bash
   docker compose up --build
   ```
   - Frontend: `http://localhost:5173` (or `FRONTEND_PORT` from `.env`)
   - Backend API: `http://localhost:8000/api/v1`
   - Swagger: `http://localhost:8000/api/v1/docs`

4. **Alternative: local harness (hot-reload)**
   ```bash
   ./harness up
   ```

5. **Run tests**
   ```bash
   ./scripts/lint.sh
   DATABASE_URL=postgresql+psycopg2://ticket_user:<password>@localhost:5432/ticket_db ./scripts/test-backend.sh
   cd apps/frontend && npm test -- --run
   ```

6. **Seed users** (password from `SEED_USER_PASSWORD` in `.env`): `admin@example.com`, `agent@example.com`, `user@example.com`
