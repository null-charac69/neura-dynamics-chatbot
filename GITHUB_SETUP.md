# GitHub Setup Instructions

## Initial Git Setup (if not already initialized)

```bash
# Initialize git repository
git init

# Add all files
git add .

# Make initial commit
git commit -m "Initial commit: LangGraph Weather & PDF RAG Agent"

# Add remote repository (replace with your GitHub repo URL)
git remote add origin https://github.com/your-username/neura-dynamics.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## If Repository Already Exists

```bash
# Check current status
git status

# Add all changes
git add .

# Commit changes
git commit -m "Prepare project for GitHub: Add .gitignore, .env.example, and update README"

# Push to GitHub
git push origin main
```

## Important Notes

- ✅ `.env` file is already in `.gitignore` - your API keys will NOT be committed
- ✅ PDF files in `data/` are ignored (but `data/.gitkeep` preserves the directory)
- ✅ All Python cache files (`__pycache__/`) are ignored
- ✅ Virtual environment (`.venv/`) is ignored

## Files Created for GitHub

- `.gitignore` - Excludes sensitive files and build artifacts
- `.env.example` - Template for environment variables (safe to commit)
- `LICENSE` - MIT License
- `CONTRIBUTING.md` - Contribution guidelines
- `README.md` - Updated with Gemini API instructions

## Before Pushing

1. ✅ Review `.gitignore` to ensure no sensitive files are included
2. ✅ Verify `.env` is not tracked: `git status` should not show `.env`
3. ✅ Check that `data/*.pdf` files are ignored
4. ✅ Ensure all API keys are in `.env` (not hardcoded)

## Security Checklist

- [x] `.env` file is in `.gitignore`
- [x] No API keys in source code
- [x] `.env.example` contains placeholder values only
- [x] PDF files excluded from repository
- [x] Virtual environment excluded

