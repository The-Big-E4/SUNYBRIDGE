// path: ./setup-dev.sh
#!/bin/bash

echo "🔧 Setting up SUNY Bridge development environment..."

# Create Python virtual environment for API
echo "📦 Setting up Python environment..."
cd api
if [ ! -d ".venv" ]; then
    python -m venv .venv
fi

# Activate virtual environment and install dependencies
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source .venv/Scripts/activate
else
    source .venv/bin/activate
fi

pip install -r requirements.txt
cd ..

# Install Node.js dependencies for web
echo "📦 Setting up Node.js environment..."
cd web
npm install
cd ..

echo "✅ Development environment setup complete!"
echo ""
echo "🚀 To start development:"
echo "  1. Run: bash scripts/demo.sh"
echo "  2. Or use VS Code tasks: Ctrl+Shift+P > 'Tasks: Run Task' > 'Docker: Start All Services'"
echo ""
echo "🔧 To install VS Code extensions:"
echo "  1. Open Command Palette: Ctrl+Shift+P"
echo "  2. Run: 'Extensions: Show Recommended Extensions'"
echo "  3. Install all recommended extensions"


