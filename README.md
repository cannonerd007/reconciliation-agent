# Reconciliation Agent

A full-stack application for data reconciliation using deterministic matching, fuzzy matching, and LLM-based reasoning.

## Project Structure

```
├── backend/                    # FastAPI backend server
│   ├── app/
│   │   ├── main.py            # FastAPI application entry
│   │   ├── api/               # API routes
│   │   ├── core/              # Configuration
│   │   ├── schemas/           # Pydantic schemas
│   │   └── services/          # Business logic
│   ├── requirements.txt        # Python dependencies
│   └── tests/                 # Backend tests
│
└── frontend/                   # React + Vite frontend
    ├── src/
    │   ├── components/        # React components
    │   ├── services/          # API client
    │   └── main.jsx           # Entry point
    ├── package.json           # Node dependencies
    └── vite.config.js         # Vite configuration
```

## Features

- **Deterministic Matching**: Rule-based data reconciliation
- **Fuzzy Matching**: Similarity-based matching for approximate data
- **LLM Reasoning**: AI-powered reasoning for complex reconciliation
- **Web UI**: Modern React interface for data upload and analysis
- **RESTful API**: Comprehensive API for programmatic access

## Prerequisites

- Python 3.9+
- Node.js 16+
- npm or yarn

## Quick Start

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload
```

Backend runs on `http://localhost:8000`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend runs on `http://localhost:5173`

## API Documentation

Once backend is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Environment Variables

### Backend (`.env` file)

```env
DEBUG=False
API_HOST=0.0.0.0
API_PORT=8000
ALLOWED_ORIGINS=http://localhost:3000,https://yourdomain.com
```

### Frontend (`.env.production` file)

```env
VITE_API_URL=https://your-backend-url/api/v1
```

## Deployment

Detailed deployment instructions are available in [GITHUB_DEPLOYMENT_GUIDE.md](./GITHUB_DEPLOYMENT_GUIDE.md)

### Quick Deployment Summary

- **Frontend**: Deploy to Vercel via GitHub integration
- **Backend**: Deploy to Railway, Heroku, or AWS
- See GITHUB_DEPLOYMENT_GUIDE.md for step-by-step instructions

## Development

### Running Tests

```bash
cd backend
pytest tests/
```

### Code Style

```bash
# Format code
black backend/

# Lint
flake8 backend/
```

## Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Commit changes: `git commit -am 'Add feature'`
3. Push to branch: `git push origin feature/your-feature`
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation in GITHUB_DEPLOYMENT_GUIDE.md
