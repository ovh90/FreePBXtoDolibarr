# How to Push Documentation to GitHub

## Quick Method: Use the Script

Run the provided script:
```bash
cd /root/FreePBXtoDolibarr
./push_documentation.sh
```

The script will:
1. Install git if needed
2. Initialize the repository
3. Add the documentation files
4. Create a commit
5. Show you how to push

## Manual Method

If you prefer to do it manually:

### 1. Install Git
```bash
yum install -y git
```

### 2. Initialize Repository
```bash
cd /root/FreePBXtoDolibarr
git init
git remote add origin https://github.com/ovh90/FreePBXtoDolibarr.git
```

### 3. Configure Git (if needed)
```bash
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

### 4. Add and Commit Files
```bash
git add DEPLOYMENT_STATUS.md INSTALLATION_INSTRUCTIONS.md install_requests.sh push_documentation.sh
git commit -m "Add deployment documentation and installation instructions"
```

### 5. Push to Repository

**Option A: If you have write access to the repository:**
```bash
git push origin main
# or if the default branch is master:
git push origin master
```

**Option B: If you need to fork first:**
1. Fork the repository on GitHub: https://github.com/ovh90/FreePBXtoDolibarr
2. Add your fork as remote:
   ```bash
   git remote add fork https://github.com/YOUR_USERNAME/FreePBXtoDolibarr.git
   git push fork main
   ```
3. Create a pull request on GitHub

**Option C: Using SSH (if you have SSH keys set up):**
```bash
git remote set-url origin git@github.com:ovh90/FreePBXtoDolibarr.git
git push origin main
```

## Files to Push

The following documentation files have been created:
- `DEPLOYMENT_STATUS.md` - Deployment status and file structure
- `INSTALLATION_INSTRUCTIONS.md` - Complete installation guide
- `install_requests.sh` - Script to install Python dependencies
- `push_documentation.sh` - This push script

## Authentication

If you're prompted for credentials:
- **HTTPS**: Use a Personal Access Token (not your password)
  - Create one at: https://github.com/settings/tokens
  - Use the token as the password
- **SSH**: Ensure your SSH key is added to GitHub
  - Add key at: https://github.com/settings/keys

## Troubleshooting

### "Permission denied" error
- You may not have write access to the original repository
- Fork the repository and push to your fork instead

### "Repository not found" error
- Check the repository URL is correct
- Verify you have access to the repository

### "Updates were rejected" error
- The remote has changes you don't have locally
- Pull first: `git pull origin main --rebase`
- Then push: `git push origin main`

