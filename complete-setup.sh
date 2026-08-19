#!/bin/bash

# COMPLETE DEPLOYMENT AUTOMATION SCRIPT
# This script will guide you through creating the GitHub repo and deploying

set -e

USERNAME="cannonerd007"
REPO_NAME="reconciliation-agent"
REPO_URL="https://github.com/$USERNAME/$REPO_NAME.git"

echo ""
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║                                                                    ║"
echo "║         RECONCILIATION AGENT - GITHUB & DEPLOYMENT SETUP          ║"
echo "║                                                                    ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

# Step 1: Create GitHub Repository
echo "📋 STEP 1: CREATE GITHUB REPOSITORY"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Opening GitHub in your browser to create a new repository..."
echo ""
echo "Instructions:"
echo "  1. Go to: https://github.com/new"
echo "  2. Fill in:"
echo "     - Repository name: reconciliation-agent"
echo "     - Description: Reconciliation Agent with deterministic matching,"
echo "                    fuzzy matching, and LLM reasoning"
echo "     - Visibility: Private"
echo "     - Initialize: Leave ALL unchecked"
echo "  3. Click: 'Create repository'"
echo ""
echo "⏱️  Waiting for you to create the repository..."
echo ""

# Try to open browser
if command -v open &> /dev/null; then
    open "https://github.com/new"
elif command -v xdg-open &> /dev/null; then
    xdg-open "https://github.com/new"
fi

read -p "Press Enter once you've created the repository on GitHub and are ready to continue..."

# Step 2: Verify repository exists and push code
echo ""
echo "✅ STEP 2: PUSHING CODE TO GITHUB"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Repository URL: $REPO_URL"
echo ""

# Remove existing remote if it exists
git remote remove origin 2>/dev/null || true

# Add remote
echo "🔗 Setting up git remote..."
git remote add origin "$REPO_URL"

# Ensure main branch
echo "📌 Ensuring main branch..."
git branch -M main

# Push code
echo "📤 Pushing code to GitHub..."
echo ""

if git push -u origin main 2>&1; then
    echo ""
    echo "✅ SUCCESS! Your code has been pushed to GitHub!"
    echo ""
    echo "Repository: $REPO_URL"
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "NEXT: Deploy to Vercel and Railway"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "📖 For detailed deployment steps, see:"
    echo "   - QUICK_START.md (fastest way)"
    echo "   - GITHUB_DEPLOYMENT_GUIDE.md (detailed)"
    echo "   - SETUP_STEPS.sh (interactive checklist)"
    echo ""
    echo "🚀 Quick commands:"
    echo "   Frontend:  https://vercel.com/new → Import GitHub repo"
    echo "   Backend:   https://railway.app/dashboard → Deploy from GitHub"
    echo ""
else
    echo ""
    echo "❌ Failed to push to GitHub"
    echo ""
    echo "Troubleshooting:"
    echo "  1. Verify repository exists: $REPO_URL"
    echo "  2. Try manually:"
    echo "     git remote remove origin"
    echo "     git remote add origin $REPO_URL"
    echo "     git push -u origin main -v"
    echo ""
    exit 1
fi

echo ""
read -p "Press Enter to continue to deployment setup..."

# Step 3: Deploy Frontend
echo ""
echo "🌐 STEP 3: DEPLOY FRONTEND TO VERCEL"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Opening Vercel deployment..."
echo ""

if command -v open &> /dev/null; then
    open "https://vercel.com/new"
elif command -v xdg-open &> /dev/null; then
    xdg-open "https://vercel.com/new"
fi

echo "Steps:"
echo "  1. Click 'Import Git Repository'"
echo "  2. Select: reconciliation-agent"
echo "  3. Configure:"
echo "     - Root Directory: frontend"
echo "     - Build Command: npm run build"
echo "     - Output Directory: dist"
echo "  4. Click 'Deploy'"
echo "  5. Copy your Vercel URL (e.g., https://reconciliation-agent.vercel.app)"
echo ""

read -p "Paste your Vercel URL here (e.g., https://reconciliation-agent.vercel.app): " VERCEL_URL

if [ -z "$VERCEL_URL" ]; then
    echo "⚠️  Skipped Vercel URL. You'll need to set it manually later."
    VERCEL_URL=""
fi

# Step 4: Deploy Backend
echo ""
echo "🔧 STEP 4: DEPLOY BACKEND TO RAILWAY"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Opening Railway deployment..."
echo ""

if command -v open &> /dev/null; then
    open "https://railway.app/dashboard"
elif command -v xdg-open &> /dev/null; then
    xdg-open "https://railway.app/dashboard"
fi

echo "Steps:"
echo "  1. Click 'Create New Project' → 'Deploy from GitHub repo'"
echo "  2. Select: reconciliation-agent"
echo "  3. Configure:"
echo "     - Root Directory: backend"
echo "     - Start Command: uvicorn app.main:app --host 0.0.0.0 --port \$PORT"
echo "     - Environment: DEBUG=False"
echo "  4. Click 'Deploy'"
echo "  5. Copy your Railway URL (e.g., https://reconciliation-agent-prod.railway.app)"
echo ""

read -p "Paste your Railway backend URL here: " RAILWAY_URL

if [ -z "$RAILWAY_URL" ]; then
    echo "⚠️  Skipped Railway URL. You'll need to set it manually later."
    RAILWAY_URL=""
fi

# Step 5: Connect Frontend to Backend
if [ -n "$RAILWAY_URL" ] && [ -n "$VERCEL_URL" ]; then
    echo ""
    echo "🔗 STEP 5: CONNECTING FRONTEND TO BACKEND"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    
    BACKEND_API_URL="$RAILWAY_URL/api/v1"
    
    echo "Adding environment variable to Vercel..."
    echo "  Variable: VITE_API_URL"
    echo "  Value: $BACKEND_API_URL"
    echo ""
    echo "Steps:"
    echo "  1. Go to: https://vercel.com/dashboard"
    echo "  2. Click on: reconciliation-agent"
    echo "  3. Click: Settings → Environment Variables"
    echo "  4. Add:"
    echo "     Name: VITE_API_URL"
    echo "     Value: $BACKEND_API_URL"
    echo "  5. Click: Save"
    echo "  6. Go to: Deployments"
    echo "  7. Click: Redeploy"
    echo ""
    
    read -p "Press Enter once you've set the environment variable and redeployed..."
fi

# Summary
echo ""
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║                      🎉 DEPLOYMENT COMPLETE!                      ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""
echo "Your application is now live:"
echo ""
if [ -n "$VERCEL_URL" ]; then
    echo "  🌐 Frontend: $VERCEL_URL"
fi
if [ -n "$RAILWAY_URL" ]; then
    echo "  🔧 Backend: $RAILWAY_URL"
fi
echo "  📚 Repository: $REPO_URL"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📝 Test your deployment:"
echo "  1. Visit your frontend URL in a browser"
echo "  2. Try uploading a file"
echo "  3. Check browser console for errors"
echo ""
echo "📞 Need help? Check:"
echo "  - QUICK_START.md"
echo "  - GITHUB_DEPLOYMENT_GUIDE.md"
echo "  - SETUP_STEPS.sh"
echo ""
echo "🎯 Next steps:"
echo "  - Set up custom domain (optional)"
echo "  - Configure monitoring and logging"
echo "  - Add team members to repositories"
echo ""

