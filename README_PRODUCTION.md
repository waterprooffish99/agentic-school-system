# ASMS: Agentic School Management System - Production Handoff

## 1. Executive Summary

The Agentic School Management System (ASMS) is a cutting-edge educational platform designed to streamline administrative tasks, enhance learning experiences, and provide intelligent insights through AI integration. Developed with a focus on modularity, scalability, and security, ASMS delivers a comprehensive solution for school management, covering attendance, finance, student directories, academics, and intelligent agent-driven support. This MVP represents a robust and fully functional core system, ready for beta deployment and further expansion.

## 2. Tech Stack Overview

The ASMS platform is built upon a modern, high-performance, and scalable technology stack:

*   **Frontend**:
    *   **Next.js 14**: A React framework for building fast, user-friendly Progressive Web Applications (PWAs) with server-side rendering (SSR) and static site generation (SSG) capabilities.
    *   **TypeScript**: For enhanced code quality, maintainability, and early error detection.
    *   **Tailwind CSS**: A utility-first CSS framework for rapid UI development and consistent styling.
    *   **Lucide React**: A collection of beautiful and customizable open-source icons.
    *   **next-pwa**: For Progressive Web App functionality, enabling offline capabilities and improved user experience.
*   **Backend**:
    *   **FastAPI**: A modern, fast (high-performance) web framework for building APIs with Python 3.8+ based on standard Python type hints.
    *   **Pydantic**: For data validation and settings management.
    *   **SQLAlchemy (ORM)**: For robust and asynchronous database interactions.
    *   **PostgreSQL**: A powerful, open-source relational database system for persistent data storage.
    *   **Redis**: An in-memory data structure store used as a database, cache, and message broker for session management and caching.
    *   **Qdrant**: A vector similarity search engine for AI-driven features like contextual content generation.
    *   **Gunicorn**: A Python WSGI HTTP Server for UNIX, used for serving FastAPI in production environments.
*   **AI Integration**:
    *   **Gemini AI**: Google's advanced AI models, integrated for intelligent functionalities (e.g., AI Mentor, content generation).
    *   **Langfuse**: For observability and tracing of LLM applications.
*   **Containerization & Orchestration**:
    *   **Docker**: For packaging applications and their dependencies into portable containers.
    *   **Docker Compose**: For defining and running multi-container Docker applications, facilitating both development and production deployments.

## 3. Completed MVP Modules

The following core modules of the ASMS platform have been successfully implemented and validated:

*   **Principal Dashboard**: Provides a centralized overview with key performance indicators (KPIs) and analytics.
*   **Attendance Management**: Full CRUD operations for student attendance, with robust data wiring to the backend.
*   **Finance Ledger**: Integrated with transaction data, supporting Human-in-the-Loop (HITL) approval workflows.
*   **Student Directory**: A searchable student directory with detailed profiles, wired to a dedicated backend API.
*   **Academics**: Displays class lists, sections, and assigned teachers, fetched from a dedicated backend API.
*   **Settings**: Comprehensive user preferences panel, including a functional language toggle for Next.js locale context.
*   **AI Mentor**: Initial integration with AI capabilities for intelligent support and interactions (though full agent orchestration features may be ongoing).

## 4. Production Deployment

To build and launch the ASMS production stack, follow these steps:

**Prerequisites:**
1.  Ensure you have Docker and Docker Compose installed on your deployment environment.
2.  **Create `.env` file:** In the `backend/` directory, create a `.env` file. Copy the contents of `backend/.env.prod.example` into this new `.env` file and **fill in all `REQUIRED` secure values** (e.g., `SECRET_KEY`, `JWT_SECRET`, database passwords, API keys, and `CORS_ORIGINS`). `CORS_ORIGINS` should be a comma-separated list of your production frontend domains (e.g., `https://app.yourdomain.com`).
3.  Ensure your Gemini AI and Langfuse credentials (`GEMINI_API_KEY`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, and `LANGFUSE_HOST`) are set in the `backend/.env` file.

**Deployment Commands:**

1.  **Gracefully shut down any running development Docker containers (if applicable):**
    ```bash
    docker compose down
    ```

2.  **Build and boot up the complete, unified Production stack:**
    Navigate to the root directory of the ASMS project, then execute:
    ```bash
    docker compose -f docker-compose.prod.yml up -d --build
    ```
    This command will:
    *   Build the `frontend` and `backend` Docker images from their respective `Dockerfile`s (`frontend/Dockerfile` and `backend/Dockerfile`).
    *   Create and start all defined services (PostgreSQL, Redis, Qdrant, Backend, Frontend) in detached mode (`-d`).
    *   The `--build` flag ensures that the images are rebuilt from their Dockerfiles, incorporating any latest code changes.

3.  **Verify that all containers are running and healthy:**
    ```bash
    docker compose -f docker-compose.prod.yml ps
    ```
    Confirm that `asms-prod-backend` and `asms-prod-frontend` (and other services) are in a `healthy` or `running` state.

4.  **Access the live production build:**
    Once all services are up and healthy, the frontend application will be accessible via your web browser at:
    ```
    http://localhost:3000
    ```
    (Note: This URL assumes you are accessing it from the host machine running Docker, and port 3000 is not blocked or remapped. If deployed to a remote server, replace `localhost` with your server's IP address or domain name configured to point to port 3000.)

This concludes the engineering sprint for the ASMS MVP.
