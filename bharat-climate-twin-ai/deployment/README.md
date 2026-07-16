# 🚢 Bharat Climate Twin AI — Deployment & Orchestration

The `deployment/` directory handles container configurations, environment provisioning, and orchestration manifests for development, staging, and production environments.

---

## 📂 Deployment Configuration Files

*   **`docker-compose.dev.yml`**: Orchestrates local development containers (FastAPI server, React client, Postgres database with PostGIS extensions) with volume hot-reloading.
*   **`docker-compose.prod.yml`**: Optimized production orchestration with minimized static bundle servers and environment caching.
*   **`Dockerfile.backend`**: Multi-stage Python 3.11+ build utilizing Uvicorn.
*   **`Dockerfile.frontend`**: Nginx static hosting for the React web app.
*   **`Dockerfile.ai`**: Specialized Python image with CUDA and PyTorch bindings for running AI model training and predictions on GP-GPUs.
*   **`k8s/`**: Kubernetes YAML manifests for scaling replication controllers (Horizontal Pod Autoscalers).

---

## ⚡ Deployment Guidelines

### Dev Environment Launch
Deploy local dependencies and apps via Compose:
```bash
docker-compose -f deployment/docker-compose.dev.yml up -d
```

### Production Build
Compile static chunks and run optimized API containers:
```bash
docker-compose -f deployment/docker-compose.prod.yml up --build -d
```
Production variables should be managed through secure secrets (e.g., Docker Swarm Secrets or HashiCorp Vault).
