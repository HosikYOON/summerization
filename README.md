# AI News Summarization & Curation Platform

An end-to-end AI-powered news summarization platform with full MLOps pipeline, demonstrating expertise in ML research/operations, service development, NLP, and cloud/DevOps practices.

## Features

- 📰 **Korean News Summarization**: BART/T5-based abstractive summarization
- 🤔 **Question Answering**: BERT/ELECTRA-based QA on news articles
- 🔄 **Automated Data Pipeline**: Web scraping and data processing
- 🚀 **Production-Ready API**: FastAPI backend with async support
- 💻 **Modern UI**: Next.js + TypeScript frontend with analytics dashboard
- ☁️ **AWS Deployment**: ECS-based containerized deployment
- 🔧 **MLOps Pipeline**: GitHub Actions CI/CD with automated testing
- 📊 **Monitoring**: Prometheus + Grafana observability stack

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Data Pipeline  │────▶│   ML Models      │────▶│  FastAPI        │
│  (Scrapy)       │     │  (BART/BERT)     │     │  Backend        │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                            │
                                                            │
┌─────────────────┐     ┌──────────────────┐              │
│  Next.js UI     │────▶│  AWS ECS         │◀─────────────┘
│  Dashboard      │     │  Infrastructure  │
└─────────────────┘     └──────────────────┘
```

## Project Structure

```
summerization/
├── 00_data_pipeline/      # Data collection & processing
├── 10_ml_models/          # Model training & optimization
├── 20_backend/            # FastAPI service
├── 30_frontend/           # Next.js application
├── 40_infrastructure/     # AWS & deployment configs
├── 50_monitoring/         # Prometheus & Grafana
└── docs/                  # Documentation
```

## Tech Stack

- **ML/NLP**: PyTorch, Hugging Face Transformers, ONNX Runtime
- **Backend**: FastAPI, SQLAlchemy, PostgreSQL
- **Frontend**: Next.js, TypeScript, Chart.js
- **DevOps**: Docker, GitHub Actions, Terraform
- **Cloud**: AWS (ECS, RDS, ECR, ALB)
- **Monitoring**: Prometheus, Grafana

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- PostgreSQL 14+
- Docker & Docker Compose

### Local Development

1. **Clone the repository**
```bash
git clone <repository-url>
cd summerization
```

2. **Set up PostgreSQL**
```bash
# Using Docker
docker run -d \
  --name news-postgres \
  -e POSTGRES_DB=news_db \
  -e POSTGRES_USER=news_user \
  -e POSTGRES_PASSWORD=news_pass \
  -p 5432:5432 \
  postgres:14
```

3. **Initialize database**
```bash
psql -h localhost -U news_user -d news_db -f 00_data_pipeline/schema.sql
```

4. **Start backend**
```bash
cd 20_backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

5. **Start frontend**
```bash
cd 30_frontend
npm install
npm run dev
```

6. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Model Training

See [docs/model-training.md](docs/model-training.md) for detailed instructions on training the summarization and QA models.

## Deployment

See [docs/deployment.md](docs/deployment.md) for AWS deployment instructions.

## Monitoring

Access Grafana dashboards at your ALB endpoint on port 3001 after deployment.

## Performance Metrics

- **Summarization Model**: ROUGE-L > 0.35
- **QA Model**: F1 Score > 0.70
- **API Latency**: p95 < 500ms
- **Inference Time**: < 200ms per request

## License

MIT

## Contact

[Your Name] - [Your Email]
