# GitHub Push Instructions

## Step-by-Step

### 1. Create a GitHub Repository
1. Go to https://github.com → Click **New repository**
2. Name it: `eventsphere-booking-system`
3. Set to **Public** (required for TCS submission)
4. Do NOT initialize with README (you already have one)
5. Click **Create repository**

### 2. Open Terminal in VS Code
Press `` Ctrl+` `` in VS Code to open the integrated terminal.

### 3. Initialize and Push

```bash
# Navigate to your project folder
cd path/to/eventsphere

# Initialize git
git init

# Add all files
git add .

# First commit
git commit -m "Initial commit: EventSphere booking system with Flask backend"

# Add your GitHub remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/eventsphere-booking-system.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### 4. Verify on GitHub
- Go to your repository URL
- Check all files are uploaded:
  - `backend/` folder with all Python files
  - `frontend/` folder with HTML/CSS/JS
  - `README.md` visible on the main page
  - `docs/` folder with test cases

---

## For TCS Submission
When submitting, provide:
- **GitHub URL**: `https://github.com/YOUR_USERNAME/eventsphere-booking-system`
- **Live demo**: Not required (local Flask app)
- The `docs/test_cases.md` serves as your test design document
