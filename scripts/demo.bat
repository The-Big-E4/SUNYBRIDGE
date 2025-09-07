// path: ./scripts/demo.bat
@echo off
setlocal

echo 🚀 SUNY Bridge MVP Demo Setup
echo ==============================

REM Check if Docker is running
echo Checking Docker...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not installed or not running.
    echo Please install Docker Desktop first: https://www.docker.com/products/docker-desktop/
    pause
    exit /b 1
)

echo ✅ Docker is available

REM Create environment files if they don't exist
echo 📝 Setting up environment files...
if not exist .env (
    copy env.example .env
    echo ✅ Created .env file
)

if not exist api\.env (
    copy api\env.example api\.env
    echo ✅ Created api\.env file
)

if not exist web\.env (
    copy web\env.example web\.env
    echo ✅ Created web\.env file
)

REM Build and start services
echo 🔨 Building and starting services...
docker compose down -v 2>nul
docker compose build
docker compose up -d

REM Wait for services to be ready
echo ⏳ Waiting for services to start...
timeout /t 15 /nobreak >nul

REM Check if services are healthy
echo 🏥 Checking service health...
:check_api
curl -s http://localhost:8000/health >nul 2>&1
if %errorlevel% neq 0 (
    echo ⏳ Waiting for API...
    timeout /t 2 /nobreak >nul
    goto check_api
)
echo ✅ API is ready

:check_web
curl -s http://localhost:3000 >nul 2>&1
if %errorlevel% neq 0 (
    echo ⏳ Waiting for Web app...
    timeout /t 2 /nobreak >nul
    goto check_web
)
echo ✅ Web app is ready

echo.
echo 🎉 SUNY Bridge MVP is ready!
echo ==============================
echo.
echo 🌐 Web Application: http://localhost:3000
echo 🔧 API Documentation: http://localhost:8000/docs
echo 🗄️  Database: localhost:5432 (postgres/postgres)
echo.
echo 🎯 Demo Instructions:
echo ====================
echo 1. Open http://localhost:3000 in your browser
echo 2. Click 'Start Planning Your Transfer'
echo 3. Paste the sample transcript from api\app\tests\fixtures\transcript_fsc_cs.txt
echo 4. Select FSC as source school and SBU as target school
echo 5. Select Computer Science program
echo 6. Review the transfer plan results
echo.
echo 🛑 To Stop Services:
echo ====================
echo   docker compose down
echo.
echo 🔄 To Reset Everything:
echo ========================
echo   docker compose down -v
echo   docker compose up -d
echo.
echo ✅ Demo setup complete! Happy testing! 🎉
pause
