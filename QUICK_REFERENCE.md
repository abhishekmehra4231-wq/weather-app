# 🚀 Quick Deployment Command Reference

## Local Testing (Before Deploying)

```powershell
# Test locally with all deployment settings
$env:FLASK_ENV = "production"
python weather_web.py

# Then open: http://localhost:5000
```

## GitHub Setup (One-Time)

```powershell
cd "C:\Users\ABHI\OneDrive\Desktop\PYTHON PROJECTS"

# Initialize Git
git init
git add .
git commit -m "Initial commit: Weather app"

# Add GitHub remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/weather-app.git
git branch -M main
git push -u origin main
```

## Push Updates to GitHub (Repeat for Each Change)

```powershell
git add .
git commit -m "Your message here"
git push
```

## Files for Deployment

| File | Purpose |
|------|---------|
| `requirements.txt` | Lists all Python packages to install |
| `Procfile` | Tells Render how to run your app |
| `runtime.txt` | Specifies Python version (3.11.7) |
| `weather_web.py` | Main Flask app (UPDATED for environment variables) |
| `.gitignore` | Excludes unnecessary files from Git |

## Render Deployment Steps

### 1. Create GitHub Repo
- Go to github.com → New Repository
- Name: `weather-app`
- Push your code (commands above)

### 2. Create Render Account
- Visit render.com
- Sign up with GitHub

### 3. Deploy on Render
- Click "New +" → "Web Service"
- Connect GitHub & select weather-app
- Settings:
  - Name: `weather-app`
  - Environment: `Python 3`
  - Build Command: `pip install -r requirements.txt`
  - Start Command: `python weather_web.py`
  - Plan: `Free`
- Click "Create Web Service"

### 4. Get Your URL
- Render generates: `https://weather-app-xxxxx.onrender.com`
- Share this with anyone!

## Environment Variables (On Render)

If needed later, add in Settings → Environment:
```
FLASK_ENV=production
```

## Monitoring

- **Logs**: See console output and errors
- **Events**: View deployment history
- **Metrics**: Monitor CPU/memory usage

## Making Updates

```powershell
# Make changes to your code locally
# Then:
git add .
git commit -m "Description of changes"
git push

# Render automatically redeploys (1-2 mins)
```

## Free Plan Limits

- ⏰ 750 free hours/month
- 🔄 Auto-redeploy from GitHub
- 💤 Spins down after 15 mins inactivity (30s to wake up)
- 🔒 Free SSL/HTTPS

## Upgrade to Paid (Optional)

- $7/month for 24/7 uptime
- Better performance
- Custom domains included
