#!/bin/bash
# Script to push to GitHub using SSH key with passphrase

REPO_URL="git@github.com:ovh90/FreePBXtoDolibarr.git"
KEY_FINGERPRINT="SHA256:uAhxfYtuPnWiqiFD/xvQ9JS9sHi8l6BwDsYLuaMwsno"
PASSPHRASE="0a1B9c2D!"

echo "FreePBX-Dolibarr Integration - GitHub Push Script"
echo "=================================================="
echo ""

# Check if SSH key exists in common locations
SSH_KEY=""
for key_path in ~/.ssh/id_rsa ~/.ssh/id_ed25519 ~/.ssh/id_ecdsa ~/.ssh/github_key ~/.ssh/id_dsa; do
    if [ -f "$key_path" ]; then
        # Check fingerprint
        fingerprint=$(ssh-keygen -lf "$key_path" 2>/dev/null | awk '{print $2}')
        if [ "$fingerprint" = "$KEY_FINGERPRINT" ]; then
            SSH_KEY="$key_path"
            echo "Found matching SSH key: $SSH_KEY"
            break
        fi
    fi
done

if [ -z "$SSH_KEY" ]; then
    echo "SSH key with fingerprint $KEY_FINGERPRINT not found in standard locations."
    echo ""
    echo "Please provide the path to your SSH private key file:"
    read -p "SSH key path: " SSH_KEY
    
    if [ ! -f "$SSH_KEY" ]; then
        echo "Error: Key file not found: $SSH_KEY"
        exit 1
    fi
fi

# Set key permissions
chmod 600 "$SSH_KEY"

# Set up SSH agent and add key
echo "Setting up SSH agent..."
eval "$(ssh-agent -s)"

# Use expect to provide passphrase (if expect is available)
if command -v expect &> /dev/null; then
    expect << EOF
spawn ssh-add "$SSH_KEY"
expect "Enter passphrase"
send "$PASSPHRASE\r"
expect eof
EOF
else
    echo "Note: 'expect' not available. You may be prompted for passphrase."
    echo "Passphrase: $PASSPHRASE"
    ssh-add "$SSH_KEY"
fi

# Test SSH connection
echo ""
echo "Testing SSH connection to GitHub..."
ssh -T git@github.com -o StrictHostKeyChecking=no 2>&1 | head -3

# Set remote URL
echo ""
echo "Setting remote URL..."
git remote set-url origin "$REPO_URL"

# Push to repository
echo ""
echo "Pushing to GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Successfully pushed to GitHub!"
    echo "Repository: https://github.com/ovh90/FreePBXtoDolibarr"
else
    echo ""
    echo "✗ Push failed. Please check:"
    echo "  1. SSH key is correct and has access to the repository"
    echo "  2. Repository exists and you have write access"
    echo "  3. Network connectivity to GitHub"
fi

