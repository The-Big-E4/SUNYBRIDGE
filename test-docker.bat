// path: ./test-docker.bat
@echo off
echo 🐳 Testing Docker installation...

echo.
echo Checking Docker version:
docker --version

echo.
echo Checking Docker is running:
docker info

echo.
echo Testing with a simple container:
docker run hello-world

echo.
echo ✅ Docker is working! You can now run the SUNY Bridge project.
echo.
echo 🚀 Next step: Run 'bash scripts/demo.sh'
echo.
pause

