# GitHub Repository & Deployment Guide

Your project is ready to be pushed to GitHub! Your local git repository has been initialized with all your code.

## Step 1: Create GitHub Repository

1. Go to https://github.com/new
2. Fill in the repository details:
   - **Repository name:** `reconciliation-agent`
   - **Description:** "Reconciliation Agent with deterministic matching, fuzzy matching, and LLM reasoning"
   - **Visibility:** Private
   - **Do NOT initialize** with README, .gitignore, or license (we already have these)
3. Click "Create repository"

## Step 2: Push Your Code to GitHub

After creating the repository, run these commands in your terminal:

```bash
cd /Users/alokchauhan/Desktop/reconciliation-agent

# Set the remote URL (replace 'cannonerd007' with your username if different)
git remote add origin https://github.com/cannonerd007/reconciliation-agent.git

# Rename branch to main if needed
git branch -M main

# Push the code
git push -u origin main
```

**Note:** When prompted for authentication, use your GitHub Personal Access Token as the password.

## Step 3: Configure Backend for Deployment

Before deploying, make sure your backend has proper configuration for production:

### Update `backend/app/core/config.py`:
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DEBUG: bool = False
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Reconciliation Agent"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

### Create `backend/.env.example`:
```
DEBUG=False
API_HOST=0.0.0.0
API_PORT=8000
```

### Update `backend/app/main.py` for production:
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

app = FastAPI(title="Reconciliation Agent API")

# Configure CORS
origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "healthy"}
```

## Step 4: Deploy to Vercel (Frontend)

### Prerequisites:
- Vercel account (sign up at https://vercel.com)
- Your code should already be on GitHub

### Steps:

1. **Login to Vercel:**
   - Go to https://vercel.com/dashboard
   - Click "Add New..." → "Project"
   
2. **Import GitHub Repository:**
   - Click "Import Git Repository"
   - Select `cannonerd007/reconciliation-agent`
   - Click "Import"

3. **Configure Project:**
   - **Framework Preset:** Vite
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
   - **Environment Variables:** Add any needed variables
   - Click "Deploy"

4. **Add Backend URL:**
   - After deployment, go to Settings → Environment Variables
   - Add: `VITE_API_URL=https://your-backend-url/api/v1`
   - Redeploy

### Update Frontend Configuration:

**`frontend/.env.production`:**
```
VITE_API_URL=https://your-backend-url/api/v1
```

## Step 5: Deploy Backend (Multiple Options)

### Option A: Railway (Recommended for Python)

1. Go to https://railway.app
2. Click "Create New Project" → "Deploy from GitHub repo"
3. Select `cannonerd007/reconciliation-agent`
4. Configure:
   - **Root Directory:** `backend`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables:
   - `DEBUG=False`
   - `PORT=8000`
6. Deploy

### Option B: Heroku

1. Go to https://dashboard.heroku.com
2. Create a new app
3. Connect to your GitHub repository
4. Configure:
   - **Buildpack:** Python
5. Add Procfile to backend root:
```
web: gunicorn -w 4 -b 0.0.0.0:$PORT app.main:app
```
6. Deploy

### Option C: AWS Elastic Beanstalk

1. Install AWS CLI
2. Run: `eb init -p python-3.11 reconciliation-agent`
3. Create environment: `eb create prod`
4. Deploy: `eb deploy`

## Step 6: Update Frontend to Use Deployed Backend

Once your backend is deployed, update your frontend's production environment:

1. In Vercel dashboard, go to your project Settings
2. Add environment variable:
   - `VITE_API_URL=https://your-deployed-backend-url/api/v1`
3. Trigger a redeploy by pushing a commit or clicking "Redeploy"

## Verification Checklist

- [ ] Code pushed to GitHub
- [ ] Frontend deployed to Vercel
- [ ] Backend deployed (Railway/Heroku/AWS)
- [ ] Frontend → Backend communication working
- [ ] Database connections configured
- [ ] API health check returning 200 OK
- [ ] Repository settings configured (private/public, collaborators)
- [ ] Branch protection rules set up (if needed)

## Troubleshooting

### Backend deployment issues:
- Check logs: `railway logs` or Heroku dashboard
- Verify Python version matches
- Ensure all dependencies in `requirements.txt`
- Check environment variables are set

### Frontend deployment issues:
- Check build logs in Vercel dashboard
- Verify `VITE_API_URL` environment variable is set
- Clear browser cache and rebuild
- Check CORS configuration on backend

### Git push issues:
- Make sure `.gitignore` is properly configured
- Verify remote URL: `git remote -v`
- Clear git credentials if needed: `git config --global credential.helper ""`
