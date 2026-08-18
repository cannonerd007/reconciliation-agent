#!/bin/bash
# STEP-BY-STEP DEPLOYMENT GUIDE
# Run this script to see all deployment steps

cat << 'EOF'

╔══════════════════════════════════════════════════════════════════════════╗
║                   RECONCILIATION AGENT DEPLOYMENT GUIDE                 ║
║                        Complete Setup Checklist                         ║
╚══════════════════════════════════════════════════════════════════════════╝

📋 PREREQUISITES (Check these first)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ☐ GitHub account created (https://github.com)
  ☐ Vercel account created (https://vercel.com)
  ☐ Railway account created (https://railway.app)
  ☐ GitHub Personal Access Token created (https://github.com/settings/tokens)
  ☐ Git installed on your machine


🚀 STEP 1: CREATE GITHUB REPOSITORY (5 minutes)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  1. Go to: https://github.com/new
  
  2. Fill in the repository details:
     ┌─ Repository name
     │  └─> reconciliation-agent
     │
     ├─ Description (optional)
     │  └─> "Reconciliation Agent with deterministic matching, 
     │        fuzzy matching, and LLM reasoning"
     │
     ├─ Visibility
     │  └─> Private (as you selected earlier)
     │
     └─ Initialize repository
        └─> DO NOT check "Add a README file"
        └─> DO NOT check "Add .gitignore"
        └─> DO NOT check "Choose a license"

  3. Click: "Create repository"

  4. Copy the HTTPS URL (looks like):
     https://github.com/cannonerd007/reconciliation-agent.git


✅ STEP 2: PUSH CODE TO GITHUB (2 minutes)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Run in your terminal:

    cd /Users/alokchauhan/Desktop/reconciliation-agent
    bash deploy.sh

  OR manually run:

    git remote add origin https://github.com/cannonerd007/reconciliation-agent.git
    git branch -M main
    git push -u origin main

  When prompted for authentication:
  - Username: cannonerd007
  - Password: (use your GitHub Personal Access Token, NOT your password)

  ✓ Wait for push to complete
  ✓ You should see: "Branch 'main' set up to track remote branch 'main'"


🌐 STEP 3: DEPLOY FRONTEND TO VERCEL (10 minutes)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  1. Go to: https://vercel.com/dashboard
  
  2. Click: "Add New..." → "Project"
  
  3. If prompted to authorize GitHub:
     - Click: "Install Vercel for GitHub"
     - Select your account
     - Authorize the installation
  
  4. Click: "Import Git Repository"
  
  5. Find and select: "reconciliation-agent"
  
  6. Configure your project:
     ┌─ FRAMEWORK PRESET
     │  └─> Vite
     │
     ├─ ROOT DIRECTORY
     │  └─> frontend/
     │
     ├─ BUILD COMMAND
     │  └─> npm run build
     │
     ├─ OUTPUT DIRECTORY
     │  └─> dist
     │
     └─ ENVIRONMENT VARIABLES (for now, leave empty)
  
  7. Click: "Deploy"
  
  8. Wait for deployment to complete (~2-3 minutes)
  
  9. Once done, note your Vercel URL:
     Example: https://reconciliation-agent.vercel.app
     
     (It will show at the top of the page)

  ✓ Test your frontend loads at the URL


🔧 STEP 4: DEPLOY BACKEND TO RAILWAY (10 minutes)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  1. Go to: https://railway.app/dashboard
  
  2. Click: "Create New Project"
  
  3. Select: "Deploy from GitHub repo"
  
  4. You'll see GitHub authorization:
     - Click: "Install Railway"
     - Authorize Railway to access your GitHub
  
  5. Find and select: "reconciliation-agent"
  
  6. Configure deployment:
     ┌─ Service Name
     │  └─> Leave as default or name it "api"
     │
     ├─ ROOT DIRECTORY
     │  └─> backend
     │
     └─ Environment variables (click "New Variable"):
        ├─ DEBUG → False
        ├─ ALLOWED_ORIGINS → (you'll set this after Vercel deploys)
        └─ PORT → 8000 (Railway sets this automatically)
  
  7. Click: "Deploy"
  
  8. Wait for deployment (~3-5 minutes)
  
  9. Once deployed, you'll see:
     - Domain (your backend URL)
     - Example: https://reconciliation-agent-prod.railway.app
     
     COPY THIS URL - you'll need it next!


🔗 STEP 5: CONNECT FRONTEND TO BACKEND (5 minutes)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Now that your backend is deployed, connect it to your frontend:

  1. Go to Vercel dashboard: https://vercel.com/dashboard
  
  2. Click on your project: "reconciliation-agent"
  
  3. Click: "Settings" (top navigation)
  
  4. Click: "Environment Variables" (left sidebar)
  
  5. Add a new variable:
     ┌─ NAME
     │  └─> VITE_API_URL
     │
     └─ VALUE
        └─> https://your-railway-backend-url/api/v1
           (Replace with your actual Railway URL from Step 4)
           Example: https://reconciliation-agent-prod.railway.app/api/v1
  
  6. Click: "Save"
  
  7. Go to "Deployments" tab
  
  8. Click: "Redeploy" on the latest deployment
  
  9. Wait for redeployment (~2-3 minutes)
  
  10. Visit your Vercel URL again - it should now connect to the backend!


🧪 STEP 6: TEST YOUR DEPLOYMENT (5 minutes)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  1. Visit your frontend: https://reconciliation-agent.vercel.app
  
  2. Check browser console (F12 or Cmd+Option+I):
     ☐ No CORS errors
     ☐ No 404 errors
  
  3. Test backend directly:
     - Visit: https://your-railway-url/health
     - Should see: {"status": "healthy"}
     
     - Visit: https://your-railway-url/docs
     - Should see Swagger UI
  
  4. Try uploading a file in the frontend
  
  5. Check that data appears in the reconciliation table


📝 STEP 7: UPDATE BACKEND ORIGINS (Final step)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Once testing is complete, restrict backend to only accept requests from 
  your Vercel frontend:

  1. Go to Railway dashboard: https://railway.app
  
  2. Click on your "reconciliation-agent" project
  
  3. Click on the "api" service
  
  4. Click: "Variables"
  
  5. Update ALLOWED_ORIGINS:
     ┌─ NAME
     │  └─> ALLOWED_ORIGINS
     │
     └─ VALUE
        └─> https://reconciliation-agent.vercel.app
  
  6. Wait for automatic redeployment


🎉 ALL DONE!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Your application is now:
  ✅ On GitHub (https://github.com/cannonerd007/reconciliation-agent)
  ✅ Frontend deployed on Vercel (https://reconciliation-agent.vercel.app)
  ✅ Backend deployed on Railway (https://your-railway-url)
  ✅ Connected and working together


🆘 TROUBLESHOOTING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Problem: "Repository not found" when pushing
  Solution: Make sure repository exists at https://github.com/cannonerd007/reconciliation-agent
            If not, create it manually at https://github.com/new

  Problem: CORS errors in browser console
  Solution: Make sure ALLOWED_ORIGINS in Railway includes your Vercel URL
            Format: https://reconciliation-agent.vercel.app

  Problem: 404 errors when trying to reach backend
  Solution: Verify VITE_API_URL in Vercel environment variables
            Should be: https://your-railway-url/api/v1
            Test directly in browser: https://your-railway-url/health

  Problem: Build fails on Vercel
  Solution: Check build logs in Vercel dashboard
            Run "npm run build" locally in frontend/ folder
            Check that all dependencies are in package.json

  Problem: Backend won't deploy on Railway
  Solution: Check Railway logs in dashboard
            Verify Python version (3.9+)
            Check that all dependencies are in requirements.txt
            Verify Procfile or start command is correct


📞 SUPPORT RESOURCES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  GitHub Docs: https://docs.github.com
  Vercel Docs: https://vercel.com/docs
  Railway Docs: https://docs.railway.app
  FastAPI Docs: https://fastapi.tiangolo.com
  React Docs: https://react.dev
  Vite Docs: https://vitejs.dev


EOF

echo ""
echo "Would you like help with any specific step? Run:"
echo "  bash deploy.sh"
echo "to push your code to GitHub now!"
