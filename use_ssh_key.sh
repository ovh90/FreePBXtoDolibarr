#!/bin/bash
# Script to use SSH key with passphrase for GitHub push

KEY_FINGERPRINT="SHA256:uAhxfYtuPnWiqiFD/xvQ9JS9sHi8l6BwDsYLuaMwsno"
PASSPHRASE="0a1B9c2D!"
REPO_URL="git@github.com:ovh90/FreePBXtoDolibarr.git"

echo "FreePBX-Dolibarr Integration - SSH Key Setup"
echo "============================================="
echo ""

# Check if key path provided as argument
if [ -n "$1" ]; then
    SSH_KEY="$1"
elif [ -f ~/.ssh/id_rsa ]; then
    SSH_KEY=~/.ssh/id_rsa
elif [ -f ~/.ssh/id_ed25519 ]; then
    SSH_KEY=~/.ssh/id_ed25519
else
    echo "Please provide the path to your SSH private key file."
    echo "Usage: $0 /path/to/private/key"
    echo ""
    echo "Or place your key in one of these locations:"
    echo "  ~/.ssh/id_rsa"
    echo "  ~/.ssh/id_ed25519"
    exit 1
fi

if [ ! -f "$SSH_KEY" ]; then
    echo "Error: Key file not found: $SSH_KEY"
    exit 1
fi

echo "Using SSH key: $SSH_KEY"
echo ""

# Verify fingerprint
echo "Verifying key fingerprint..."
FINGERPRINT=$(ssh-keygen -lf "$SSH_KEY" 2>/dev/null | awk '{print $2}')
if [ "$FINGERPRINT" != "$KEY_FINGERPRINT" ]; then
    echo "Warning: Key fingerprint doesn't match!"
    echo "Expected: $KEY_FINGERPRINT"
    echo "Got:      $FINGERPRINT"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✓ Key fingerprint matches!"
fi

# Set permissions
chmod 600 "$SSH_KEY"

# Start SSH agent
echo ""
echo "Starting SSH agent..."
eval "$(ssh-agent -s)" > /dev/null 2>&1

# Add key with passphrase using expect if available
if command -v expect >/dev/null 2>&1; then
    echo "Adding key to SSH agent (using expect)..."
    expect << EOF > /dev/null 2>&1
spawn ssh-add "$SSH_KEY"
expect {
    "Enter passphrase" {
        send "$PASSPHRASE\r"
        exp_continue
    }
    "Identity added" {
        exit 0
    }
    eof
}
EOF
    if [ $? -eq 0 ]; then
        echo "✓ Key added to SSH agent"
    else
        echo "Failed to add key automatically. Trying manual method..."
        echo "When prompted, enter passphrase: $PASSPHRASE"
        ssh-add "$SSH_KEY"
    fi
else
    echo "Adding key to SSH agent..."
    echo "When prompted, enter passphrase: $PASSPHRASE"
    ssh-add "$SSH_KEY"
fi

# Test GitHub connection
echo ""
echo "Testing GitHub SSH connection..."
ssh -T git@github.com -o StrictHostKeyChecking=no 2>&1 | head -3

# Configure git remote
echo ""
echo "Configuring git remote..."
cd /root/freepbx-dolibarr-integration
git remote set-url origin "$REPO_URL"

# Push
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
    echo "  1. SSH key has access to the repository"
    echo "  2. Repository exists and you have write access"
    echo "  3. Network connectivity"
fi

