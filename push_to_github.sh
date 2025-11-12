#!/bin/bash
# Script to push code to GitHub
# Usage: ./push_to_github.sh your-repo-name

if [ -z "$1" ]; then
    echo "Usage: ./push_to_github.sh <repo-name>"
    echo "Example: ./push_to_github.sh balance-bloomberg-vietnam-2025"
    exit 1
fi

REPO_NAME=$1

echo "=== Balance - Push to GitHub ==="
echo ""

# Check if remote already exists
if git remote get-url origin &>/dev/null; then
    REMOTE_URL=$(git remote get-url origin)
    echo "Remote 'origin' already exists: $REMOTE_URL"
    read -p "Do you want to overwrite it? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git remote remove origin
    else
        echo "Cancelled."
        exit 1
    fi
fi

# Add remote
REMOTE_URL="https://github.com/shiron-truong/$REPO_NAME.git"
echo "Adding remote: $REMOTE_URL"
git remote add origin "$REMOTE_URL"

# Rename branch to main if needed
CURRENT_BRANCH=$(git branch --show-current)
if [ "$CURRENT_BRANCH" != "main" ]; then
    echo "Renaming branch from '$CURRENT_BRANCH' to 'main'..."
    git branch -M main
fi

# Check if there are uncommitted changes
if [ -n "$(git status --porcelain)" ]; then
    echo "Warning: You have uncommitted changes!"
    git status --short
    read -p "Do you want to commit them now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        read -p "Enter commit message (or press Enter for default): " MESSAGE
        if [ -z "$MESSAGE" ]; then
            MESSAGE="Update: $(date '+%Y-%m-%d %H:%M:%S')"
        fi
        git add .
        git commit -m "$MESSAGE"
    fi
fi

# Push to GitHub
echo ""
echo "Pushing to GitHub..."
echo "You will be prompted for GitHub credentials."
echo "Username: shiron-truong"
echo "Password: Use Personal Access Token (not your GitHub password)"
echo ""

git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "Success! Your code has been pushed to GitHub."
    echo "Repository URL: https://github.com/shiron-truong/$REPO_NAME"
else
    echo ""
    echo "Push failed. Please check:"
    echo "1. Repository exists on GitHub: https://github.com/shiron-truong/$REPO_NAME"
    echo "2. You have correct credentials"
    echo "3. You have push permissions"
fi

