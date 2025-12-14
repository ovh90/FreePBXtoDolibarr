#!/bin/bash
# Script to push to GitHub repository
# This requires authentication - you'll need to either:
# 1. Set up SSH keys, or
# 2. Use a personal access token

echo "Pushing to GitHub repository..."
echo ""

# Option 1: If you have SSH keys set up
# git remote set-url origin git@github.com:ovh90/FreePBXtoDolibarr.git
# git push -u origin main

# Option 2: If using HTTPS with personal access token
# git remote set-url origin https://YOUR_TOKEN@github.com/ovh90/FreePBXtoDolibarr.git
# git push -u origin main

# Option 3: Manual push (will prompt for credentials)
echo "Attempting push with HTTPS (will prompt for credentials)..."
echo "If you have a personal access token, use:"
echo "  git remote set-url origin https://YOUR_TOKEN@github.com/ovh90/FreePBXtoDolibarr.git"
echo ""
echo "Or set up SSH keys and use:"
echo "  git remote set-url origin git@github.com:ovh90/FreePBXtoDolibarr.git"
echo ""

# Try HTTPS push (will prompt)
git remote set-url origin https://github.com/ovh90/FreePBXtoDolibarr.git
git push -u origin main

