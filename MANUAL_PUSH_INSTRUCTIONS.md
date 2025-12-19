# Manual Push Instructions - Using Email and Password (HTTPS)

## Quick Steps

1. **Switch to HTTPS:**
   ```bash
   cd /root/FreePBXtoDolibarr
   git remote set-url origin https://github.com/ovh90/FreePBXtoDolibarr.git
   ```

2. **Push the documentation:**
   ```bash
   git push -u origin main
   ```

3. **When prompted:**
   - **Username:** Your GitHub username or email
   - **Password:** Use a **Personal Access Token** (not your GitHub password)
     - Create one at: https://github.com/settings/tokens
     - Select scope: `repo` (full control of private repositories)
     - Copy the token and use it as the password

## Detailed Instructions

### Step 1: Verify the Commit is Ready

```bash
cd /root/FreePBXtoDolibarr
git log --oneline -1
```

You should see:
```
5e5d0bf Add deployment documentation and installation instructions
```

### Step 2: Switch Remote to HTTPS

```bash
cd /root/FreePBXtoDolibarr
git remote set-url origin https://github.com/ovh90/FreePBXtoDolibarr.git
git remote -v
```

You should see:
```
origin  https://github.com/ovh90/FreePBXtoDolibarr.git (fetch)
origin  https://github.com/ovh90/FreePBXtoDolibarr.git (push)
```

### Step 3: Create a GitHub Personal Access Token

**Important:** GitHub no longer accepts passwords for HTTPS authentication. You must use a Personal Access Token.

1. Go to: https://github.com/settings/tokens
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. Give it a name: `FreePBX Documentation Push`
4. Select expiration (or "No expiration" for convenience)
5. Select scope: **`repo`** (this gives full control of private repositories)
6. Click **"Generate token"**
7. **Copy the token immediately** - you won't be able to see it again!

### Step 4: Push to GitHub

```bash
cd /root/FreePBXtoDolibarr
git push -u origin main
```

When prompted:
- **Username:** Enter your GitHub username (or email)
- **Password:** Paste the Personal Access Token you just created

### Step 5: Verify the Push

After pushing, you can verify by:
```bash
git log --oneline -1
git branch -vv
```

Or check on GitHub: https://github.com/ovh90/FreePBXtoDolibarr

## Alternative: Store Credentials (Optional)

If you don't want to enter credentials every time:

### Option 1: Use Git Credential Helper
```bash
git config --global credential.helper store
git push -u origin main
# Enter credentials once, they'll be saved
```

### Option 2: Use Credential Cache (Temporary)
```bash
git config --global credential.helper 'cache --timeout=3600'
git push -u origin main
# Credentials cached for 1 hour
```

### Option 3: Embed Token in URL (Less Secure)
```bash
git remote set-url origin https://YOUR_TOKEN@github.com/ovh90/FreePBXtoDolibarr.git
git push -u origin main
```

Replace `YOUR_TOKEN` with your Personal Access Token.

## Troubleshooting

### "Authentication failed"
- Make sure you're using a Personal Access Token, not your password
- Verify the token has `repo` scope
- Check if the token has expired

### "Repository not found"
- Verify you have access to: https://github.com/ovh90/FreePBXtoDolibarr
- Check the repository URL is correct

### "Updates were rejected"
- The remote has changes you don't have locally
- Pull first: `git pull origin main --rebase`
- Then push: `git push -u origin main`

### "Permission denied"
- Verify your GitHub account has write access to the repository
- If not, you may need to fork the repository first

## Files Being Pushed

The following documentation files will be pushed:
- `DEPLOYMENT_STATUS.md` - Deployment status and file structure
- `INSTALLATION_INSTRUCTIONS.md` - Complete installation guide
- `PUSH_INSTRUCTIONS.md` - Git push instructions
- `install_requests.sh` - Script to install Python dependencies
- `push_documentation.sh` - Script to push documentation

## Quick Reference

```bash
# Complete push sequence
cd /root/FreePBXtoDolibarr
git remote set-url origin https://github.com/ovh90/FreePBXtoDolibarr.git
git push -u origin main
# Enter: GitHub username
# Enter: Personal Access Token (as password)
```

