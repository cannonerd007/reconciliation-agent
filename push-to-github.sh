#!/bin/bash

# Quick setup script to push to GitHub
# Usage: bash push-to-github.sh <username> <repo-name>

if [ -z "$1" ] || [ -z "$2" ]; then
    echo "Usage: bash push-to-github.sh <github-username> <repository-name>"
    echo "Example: bash push-to-github.sh cannonerd007 reconciliation-agent"
    exit 1
fi

USERNAME=$1
REPO=$2

echo "🚀 Pushing code to GitHub..."
echo "Repository: https://github.com/$USERNAME/$REPO"

# Add remote origin
git remote add origin "https://github.com/$USERNAME/$REPO.git" 2>/dev/null || \
git remote set-url origin "https://github.com/$USERNAME/$REPO.git"

# Ensure we're on main branch
git branch -M main

# Push to GitHub
git push -u origin main

if [ $? -eq 0 ]; then
    echo "✅ Code successfully pushed to GitHub!"
    echo ""
    echo "Next steps:"
    echo "1. Deploy frontend to Vercel: https://vercel.com/new"
    echo "2. Deploy backend to Railway: https://railway.app"
    echo "3. Update VITE_API_URL in Vercel environment variables"
    echo ""
    echo "See GITHUB_DEPLOYMENT_GUIDE.md for detailed instructions"
else
    echo "❌ Failed to push to GitHub"
    echo "Make sure:"
    echo "- Repository exists at https://github.com/$USERNAME/$REPO"
    echo "- You have push access"
    echo "- Your GitHub credentials are configured"
    exit 1
fi
