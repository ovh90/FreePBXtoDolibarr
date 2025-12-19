#!/bin/bash
# Script to push documentation files to the GitHub repository

set -e

cd /root/FreePBXtoDolibarr

echo "=== FreePBX to Dolibarr - Documentation Push Script ==="
echo ""

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "Git is not installed. Installing..."
    yum install -y git
fi

echo "Git version: $(git --version)"
echo ""

# Initialize git repository if not already initialized
if [ ! -d .git ]; then
    echo "Initializing git repository..."
    git init
    git remote add origin https://github.com/ovh90/FreePBXtoDolibarr.git 2>/dev/null || git remote set-url origin https://github.com/ovh90/FreePBXtoDolibarr.git
else
    echo "Git repository already initialized."
    # Check if remote exists
    if ! git remote | grep -q origin; then
        git remote add origin https://github.com/ovh90/FreePBXtoDolibarr.git
    fi
fi

echo ""
echo "Remote repository:"
git remote -v
echo ""

# Configure git user (if not already configured)
if [ -z "$(git config user.name)" ]; then
    echo "Configuring git user..."
    git config user.name "FreePBX Deployment"
    git config user.email "deployment@freepbx.local"
fi

# Fetch existing repository to see what's there
echo "Fetching from remote repository..."
git fetch origin main 2>&1 || git fetch origin master 2>&1 || echo "Note: Could not fetch from remote. This might be a new branch."

# Add documentation files
echo ""
echo "Adding documentation files..."
git add DEPLOYMENT_STATUS.md INSTALLATION_INSTRUCTIONS.md install_requests.sh push_documentation.sh

# Check if there are changes to commit
if git diff --cached --quiet; then
    echo "No changes to commit."
else
    echo ""
    echo "Committing changes..."
    git commit -m "Add deployment documentation and installation instructions

- Added DEPLOYMENT_STATUS.md with deployment status and file structure
- Added INSTALLATION_INSTRUCTIONS.md with step-by-step installation guide
- Added install_requests.sh script for dependency installation
- Added push_documentation.sh script for pushing documentation"
    
    echo ""
    echo "=== Commit created successfully ==="
    echo ""
    echo "To push to the repository, run:"
    echo "  git push origin main"
    echo "  or"
    echo "  git push origin master"
    echo ""
    echo "Note: You may need to authenticate with GitHub."
    echo "If you don't have write access, you may need to:"
    echo "  1. Fork the repository"
    echo "  2. Push to your fork"
    echo "  3. Create a pull request"
    echo ""
fi

# Show status
echo "=== Current Status ==="
git status

