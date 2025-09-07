// path: ./setup-dev.bat
@echo off
echo 🔧 Setting up SUNY Bridge development environment...

REM Create Python virtual environment for API
echo 📦 Setting up Python environment...
cd api
if not exist ".venv" (
    python -m venv .venv
)

REM Activate virtual environment and install dependencies
call .venv\Scripts\activate.bat
pip install -r requirements.txt
cd ..

REM Install Node.js dependencies for web
echo 📦 Setting up Node.js environment...
cd web
npm install
cd ..

echo ✅ Development environment setup complete!
echo.
echo 🚀 To start development:
echo   1. Run: bash scripts/demo.sh
echo   2. Or use VS Code tasks: Ctrl+Shift+P ^> 'Tasks: Run Task' ^> 'Docker: Start All Services'
echo.
echo 🔧 To install VS Code extensions:
echo   1. Open Command Palette: Ctrl+Shift+P
echo   2. Run: 'Extensions: Show Recommended Extensions'
echo   3. Install all recommended extensions

pause


