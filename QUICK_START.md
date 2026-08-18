# 🚀 QUICK START - Copy & Paste Commands

Your project is ready! Follow these exact steps to deploy everything:

## Step 1: Create GitHub Repository
Go to https://github.com/new and fill in:
- **Name:** `reconciliation-agent`
- **Visibility:** Private
- **Initialize:** Leave all unchecked (No README, .gitignore, or license)
- Click: **Create repository**

Copy the URL it gives you (should be `https://github.com/cannonerd007/reconciliation-agent.git`)

---

## Step 2: Push Code to GitHub
Copy and paste this command in your terminal:

```bash
cd /Users/alokchauhan/Desktop/reconciliation-agent
git remote add origin https://github.com/cannonerd007/reconciliation-agent.git
git branch -M main
git push -u origin main
```

When asked for password, paste your GitHub Personal Access Token.

✅ When you see "Branch 'main' set up to track remote branch 'main'" - you're done!

---

## Step 3: Deploy Frontend to Vercel

1. Open: https://vercel.com/new
2. Click "Import Git Repository"
3. Select `reconciliation-agent` from the list
4. Important settings:
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
5. Click "Deploy"
6. Wait 2-3 minutes
7. **Copy your Vercel URL** (shown at the top, like `https://reconciliation-agent.vercel.app`)

✅ Your frontend is live!

---

## Step 4: Deploy Backend to Railway

1. Open: https://railway.app/dashboard
2. Click "Create New Project" → "Deploy from GitHub repo"
3. Select `reconciliation-agent`
4. Set **Root Directory:** `backend`
5. Add these Environment Variables:
   - `DEBUG` = `False`
   - `PORT` = `8000` (Railway usually sets this automatically)
6. Click "Deploy"
7. Wait 3-5 minutes
8. **Copy your Railway URL** (shown in the Railway dashboard, like `https://reconciliation-agent-prod.railway.app`)

✅ Your backend is live!

---

## Step 5: Connect Frontend to Backend

1. Open your Vercel project: https://vercel.com/dashboard
2. Click on `reconciliation-agent`
3. Go to "Settings" → "Environment Variables"
4. Add new variable:
   - **Name:** `VITE_API_URL`
   - **Value:** `https://your-railway-url/api/v1`
     - Replace with your actual Railway URL from Step 4
     - Example: `https://reconciliation-agent-prod.railway.app/api/v1`
5. Click "Save"
6. Go to "Deployments" tab
7. Click "Redeploy" on the latest deployment
8. Wait 2-3 minutes

✅ Your frontend and backend are now connected!

---

## Step 6: Test Everything

Visit your Vercel URL and:
- ✓ Make sure it loads without errors
- ✓ Open browser console (F12) - should be no red errors
- ✓ Try uploading a file
- ✓ Verify the reconciliation table appears

Optional: Test backend directly:
```
https://your-railway-url/health
```
Should show: `{"status": "healthy"}`

---

## 🎉 You're Done!

Your application is now live:
- **Frontend:** https://reconciliation-agent.vercel.app
- **Backend:** https://your-railway-url
- **Repository:** https://github.com/cannonerd007/reconciliation-agent

---

## 📚 More Details

For more detailed instructions and troubleshooting, see:
- [GITHUB_DEPLOYMENT_GUIDE.md](GITHUB_DEPLOYMENT_GUIDE.md)
- [DEPLOYMENT_READY.md](DEPLOYMENT_READY.md)
- [SETUP_STEPS.sh](SETUP_STEPS.sh)

Or view the setup checklist:
```bash
bash SETUP_STEPS.sh
```
