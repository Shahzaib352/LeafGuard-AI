# LeafGuard-AI
An Explainable Crop Disease Detection and Advisory Platform for Pakistani Agriculture.

## Project structure

| Folder | What it holds |
|---|---|
| `frontend/` | React + Vite + Tailwind CSS web app (all screens) |
| `backend/` | Django + Django REST Framework API |
| `ai-service/` | FastAPI disease prediction service |
| `ml/` | Model training scripts and notebooks (PyTorch) |
| `docs/` | Diagrams and screenshots for the SRS |

## Tools every team member needs

- Git 2.56.1
- Node.js 26.15.0 LTS
- Python 3.15.3
- VS Code

## Running the project

1. Set up and start the backend: see `backend/README.md`
2. Set up and start the frontend: see `frontend/README.md`
3. Open http://localhost:5173

## Team workflow

- Each member works on their own branch and never pushes directly to `main`.
- When a story is finished, open a Pull Request from your branch into `main`.
- Before starting new work, bring the latest `main` into your branch: `git pull origin main`
