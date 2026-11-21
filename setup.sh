#!/bin/bash

# Setup script for Neura Dynamics Pipeline
# This script sets up the entire environment for running the application

set -e

echo "=========================================="
echo "Neura Dynamics Setup Script"
echo "=========================================="

# Check Python version
echo "Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | grep -oP 'Python \K[0-9.]+')
echo "Python version: $PYTHON_VERSION"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install requirements
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "Creating directories..."
mkdir -p data logs .streamlit

# Create .streamlit config
echo "Creating Streamlit config..."
cat > .streamlit/config.toml << EOF
[theme]
primaryColor = "#FF6B35"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"

[browser]
gatherUsageStats = false
EOF

# Setup environment file
echo "Setting up environment variables..."
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env with your API keys"
else
    echo ".env file already exists"
fi

# Create sample PDF
echo "Creating sample PDF..."
python3 create_sample_pdf.py

# Run tests
echo "Running tests..."
pytest tests/ -v --tb=short || true

# Display next steps
echo ""
echo "=========================================="
echo "Setup Complete! ✅"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env with your API keys:"
echo "   - GEMINI_API_KEY"
echo "   - OPENWEATHER_API_KEY"
echo "   - LANGSMITH_API_KEY (optional)"
echo ""
echo "2. Start Qdrant:"
echo "   docker-compose up -d"
echo ""
echo "3. Activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "4. Run the application:"
echo "   streamlit run app.py"
echo ""
echo "5. Or run the demo:"
echo "   python demo.py data/sample_document.pdf"
echo ""
echo "=========================================="
