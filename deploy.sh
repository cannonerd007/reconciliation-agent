#!/bin/bash

# Complete GitHub & Deployment Automation Script
# This script will push your code to GitHub after you create the repository manually

USERNAME="cannonerd007"
REPO_NAME="reconciliation-agent"
REPO_URL="https://github.com/$USERNAME/$REPO_NAME.git"

echo "╔════════════════════════════════════════════════════════════╗"
echo "║   RECONCILIATION AGENT - DEPLOYMENT AUTOMATION SCRIPT      ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check if git remote already exists
if git remote get-url origin > /dev/null 2>&1; then
    echo "⚠️  Remote 'origin' already exists. Updating..."
    git remote remove origin
fi

echo "📦 Setting up git remote..."
git remote add origin "$REPO_URL"
git branch -M main

echo ""
echo "🚀 Pushing code to GitHub..."
echo "   Repository: $REPO_URL"
echo ""
echo "⏳ This may take a moment on first push..."
echo ""

# Attempt to push
if git push -u origin main 2>&1; then
    echo ""
    echo "✅ SUCCESS! Code pushed to GitHub!"
    echo ""
    echo "📍 Repository URL: $REPO_URL"
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "NEXT STEPS:"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "1️⃣  DEPLOY FRONTEND TO VERCEL:"
    echo "   - Go to https://vercel.com/new"
    echo "   - Import your GitHub repository"
    echo "   - Select 'frontend' as root directory"
    echo "   - Click Deploy"
    echo ""
    echo "2️⃣  DEPLOY BACKEND TO RAILWAY:"
    echo "   - Go to https://railway.app/dashboard"
    echo "   - Create new project → Deploy from GitHub"
    echo "   - Select your repository"
    echo "   - Configure:"
    echo "       Root Directory: backend"
    echo "       Start Command: uvicorn app.main:app --host 0.0.0.0 --port \$PORT"
    echo ""
    echo "3️⃣  CONNECT FRONTEND TO BACKEND:"
    echo "   - After backend deploys, get its URL"
    echo "   - In Vercel dashboard → Settings → Environment Variables"
    echo "   - Add: VITE_API_URL = https://your-backend-url/api/v1"
    echo "   - Redeploy frontend"
    echo ""
    echo "📚 For detailed instructions, see GITHUB_DEPLOYMENT_GUIDE.md"
    echo ""
else
    echo ""
    echo "❌ FAILED to push code to GitHub"
    echo ""
    echo "Possible reasons:"
    echo "1. Repository doesn't exist at: $REPO_URL"
    echo "2. GitHub authentication failed"
    echo "3. Network connectivity issue"
    echo ""
    echo "MANUAL FIX:"
    echo "1. Verify repository exists: $REPO_URL"
    echo "2. If not, create it manually at https://github.com/new"
    echo "3. Ensure git is configured:"
    echo "   git config --global user.name \"Your Name\""
    echo "   git config --global user.email \"your@email.com\""
    echo "4. Try pushing again with verbose output:"
    echo "   git push -u origin main -v"
    echo ""
    exit 1
fi
