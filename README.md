# 🧠 Multi-Modal AI Cost Detection System

A sophisticated AI cost optimization platform that tracks, predicts, and optimizes spending across multiple LLM providers (OpenAI, Claude, Gemini, etc.) with real-time analytics and intelligent model selection.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend Dashboard                        │
│          (Real-time Cost Tracking & Predictions)            │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   FastAPI Backend                            │
├──────────────┬──────────────┬──────────────┬────────────────┤
│ Cost Engine  │ Prediction   │ Optimizer    │ Provider       │
│              │ Engine       │ Agent        │ Handler        │
└──────────┬───┴──────┬───────┴──────┬───────┴────────┬───────┘
           │          │              │                │
       ┌───▼──┬───────▼────┬─────────▼────┐      ┌────▼──────┐
       │ Text │ Image      │ Audio        │      │ Modality  │
       │Token │ Vision     │ Transcription│      │ Detector  │
       │Calc  │ Calc       │ Calc         │      │           │
       └──────┴────────────┴──────────────┘      └───────────┘
           │
    ┌──────▼─────────────────┐
    │   Provider APIs        │
    │  ┌────────┬────────┐   │
    │  │OpenAI  │Claude  │   │
    │  ├────────┼────────┤   │
    │  │Gemini  │Others  │   │
    │  └────────┴────────┘   │
    └────────────────────────┘
           │
    ┌──────▼──────────────────┐
    │  PostgreSQL + Redis    │
    │ (Cost History & Cache) │
    └───────────────────────┘
```

## Key Features

### Phase 1: Core Cost Calculation ✅
- [ ] Multi-provider token counting (OpenAI, Claude, Anthropic, Gemini)
- [ ] Real-time cost calculation based on rate cards
- [ ] Support for text, image, audio modalities
- [ ] Cost history tracking with PostgreSQL

### Phase 2: Prediction Engine 🔄
- [ ] Time-series forecasting (ARIMA/Prophet)
- [ ] Monthly spend prediction
- [ ] Budget anomaly detection
- [ ] Trend analysis and alerts

### Phase 3: Optimization Agent 🚀
- [ ] Multi-model comparison logic
- [ ] Automatic model recommendation based on cost/quality
- [ ] Cost-benefit analysis engine
- [ ] Savings opportunity identification

### Phase 4: Multi-Tenant SaaS 💼
- [ ] Team workspaces
- [ ] Budget management & alerts
- [ ] Audit logs & compliance reporting
- [ ] Usage analytics dashboard

## Quick Start

### Prerequisites
- Python 3.10+
- Docker & Docker Compose
- PostgreSQL (or use Docker)
- Redis (or use Docker)

### Setup & Run

```bash
# 1. Navigate to project
cd ai-cost-detection

# 2. Start services with Docker
docker-compose up -d

# 3. Install backend dependencies
cd backend
pip install -r requirements.txt

# 4. Create database tables
python -m app.models.database

# 5. Run FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001

# 6. Open frontend
# Navigate to http://localhost:3000
```

## Tech Stack

| Layer | Technology |
|-------|------------|
| **Backend** | FastAPI, Async/Await |
| **Database** | PostgreSQL, TimescaleDB extension |
| **Cache** | Redis |
| **ML/Prediction** | scikit-learn, Prophet |
| **Frontend** | React + Chart.js (or Vanilla JS + D3.js) |
| **Containerization** | Docker, Docker Compose |
| **Monitoring** | Prometheus (optional) |

## Project Structure

```
ai-cost-detection/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI entry point
│   │   ├── config.py         # Configuration management
│   │   ├── models/           # Database & Pydantic models
│   │   ├── services/         # Business logic (cost calc, prediction, optimization)
│   │   ├── routes/           # API endpoints
│   │   └── utils/            # Helper functions
│   ├── requirements.txt
│   ├── .env
│   └── Dockerfile
├── frontend/
│   ├── index.html
│   ├── css/
│   └── js/
├── docker-compose.yml
└── README.md
```

## API Endpoints

### Cost Calculation
```
POST /api/v1/cost/calculate
{
  "provider": "openai",
  "model": "gpt-4o",
  "input_tokens": 1500,
  "output_tokens": 800
}
```

### Cost Prediction
```
GET /api/v1/predict/monthly-spend?user_id=123
```

### Model Optimization
```
POST /api/v1/optimize/recommend
{
  "task_description": "Analyze customer sentiment",
  "quality_requirement": "high",
  "budget_limit": 100
}
```

## ENV Variables

```
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/ai_cost_db
REDIS_URL=redis://localhost:6379

# Provider APIs
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...

# App
APP_ENV=development
SECRET_KEY=your-secret-key
```

## Development Roadmap

- [x] Project structure
- [x] Core cost calculation engine
- [x] Multi-provider integration
- [ ] Time-series prediction models
- [ ] Optimization recommendation agent
- [ ] Advanced analytics dashboard
- [ ] Multi-tenant SaaS features
- [ ] Deployment (AWS/GCP)

## Performance Targets

| Metric | Target |
|--------|--------|
| Cost lookup | < 50ms |
| Prediction inference | < 200ms |
| API response | < 500ms |
| Concurrent users | 1000+ |
| Cost tracking throughput | 100K+ requests/hour |

## Contributing

This is a personal portfolio project. Feel free to fork and extend!

## License

MIT License
