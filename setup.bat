@echo off
REM Setup script for Neura Dynamics Pipeline (Windows)

echo.
echo ==========================================
echo Neura Dynamics Setup Script (Windows)
echo ==========================================
echo.

REM Check Python
echo Checking Python version...
python --version
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.9+
    exit /b 1
)

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip setuptools wheel

REM Install requirements
echo Installing Python dependencies...
pip install -r requirements.txt

REM Create necessary directories
echo Creating directories...
if not exist data mkdir data
if not exist logs mkdir logs
if not exist .streamlit mkdir .streamlit

REM Create .streamlit config
echo Creating Streamlit config...
(
    echo [theme]
    echo primaryColor = "#FF6B35"
    echo backgroundColor = "#FFFFFF"
    echo secondaryBackgroundColor = "#F0F2F6"
    echo textColor = "#262730"
    echo font = "sans serif"
    echo.
    echo [browser]
    echo gatherUsageStats = false
) > .streamlit\config.toml

REM Setup environment file
echo Setting up environment variables...
if not exist .env (
    echo Creating .env file...
    copy .env.example .env
    echo Please edit .env with your API keys
) else (
    echo .env file already exists
)

REM Create sample PDF
echo Creating sample PDF...
python create_sample_pdf.py

REM Run tests
echo Running tests...
pytest tests\ -v --tb=short

echo.
echo ==========================================
echo Setup Complete! ✅
echo ==========================================
echo.
echo Next steps:
echo 1. Edit .env with your API keys:
echo    - GEMINI_API_KEY
echo    - OPENWEATHER_API_KEY
echo    - LANGSMITH_API_KEY (optional^)
echo.
echo 2. Start Qdrant:
echo    docker-compose up -d
echo.
echo 3. Run the application:
echo    streamlit run app.py
echo.
echo 4. Or run the demo:
echo    python demo.py data/sample_document.pdf
echo.
echo ==========================================
echo.
pause
