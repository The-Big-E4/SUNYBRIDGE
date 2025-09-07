// path: ./VSCODE_SETUP.md
# VS Code Setup Guide for SUNY Bridge

This guide will help you set up the SUNY Bridge project in VS Code with all the necessary configurations, extensions, and debugging capabilities.

## 🚀 Quick Start

### Option 1: Open Workspace File (Recommended)
1. Open VS Code
2. Go to `File > Open Workspace from File...`
3. Select `suny-bridge.code-workspace`
4. VS Code will open with all configurations pre-loaded

### Option 2: Open Folder
1. Open VS Code
2. Go to `File > Open Folder...`
3. Select the `suny-bridge` project folder
4. VS Code will use the `.vscode` configurations

## 📁 Project Structure in VS Code

The workspace is organized into multiple folders for better navigation:

```
SUNY Bridge (Root)
├── API (./api)
├── Web (./web)  
├── Database (./db)
└── Scripts (./scripts)
```

## 🔧 VS Code Configurations

### Settings (`.vscode/settings.json`)
- **Python**: Configured for the API virtual environment
- **TypeScript**: Optimized for Next.js development
- **Formatting**: Auto-format on save with Black (Python) and Prettier (TypeScript)
- **Linting**: Flake8 for Python, ESLint for TypeScript
- **Testing**: Pytest integration for Python tests
- **Tailwind CSS**: IntelliSense and class completion

### Launch Configurations (`.vscode/launch.json`)
- **Debug FastAPI**: Debug the Python API server
- **Debug Next.js**: Debug the React frontend
- **Run Tests**: Execute the test suite
- **Launch Full Stack**: Debug both API and frontend simultaneously

### Tasks (`.vscode/tasks.json`)
- **Docker Commands**: Start/stop/reset services
- **Dependency Installation**: Install Python and Node dependencies
- **Testing**: Run tests and linting
- **Demo Script**: Execute the demo setup

## 🛠️ Recommended Extensions

The following extensions are automatically recommended:

### Python Development
- **Python** - Core Python support
- **Pylint** - Python linting
- **Black Formatter** - Code formatting
- **Flake8** - Additional linting

### Frontend Development
- **Tailwind CSS IntelliSense** - Tailwind class completion
- **Prettier** - Code formatting
- **TypeScript and JavaScript Language Features** - TS/JS support
- **ESLint** - JavaScript/TypeScript linting

### DevOps & Containers
- **Docker** - Container management
- **Remote - Containers** - Development in containers

### General
- **Path Intellisense** - File path autocomplete
- **Auto Rename Tag** - HTML/JSX tag management
- **YAML** - YAML file support

## 🎯 How to Use

### 1. Start Development Environment
```bash
# Using VS Code Terminal (Ctrl+`)
# Or use the task: Ctrl+Shift+P > "Tasks: Run Task" > "Docker: Start All Services"
docker compose up -d
```

### 2. Debug the API
1. Set breakpoints in Python files
2. Press `F5` or go to `Run > Start Debugging`
3. Select "Debug FastAPI"
4. The API will start in debug mode

### 3. Debug the Frontend
1. Set breakpoints in TypeScript/React files
2. Press `F5` or go to `Run > Start Debugging`
3. Select "Debug Next.js"
4. The frontend will start in debug mode

### 4. Run Tests
1. Press `F5` and select "Run Tests"
2. Or use the task: `Ctrl+Shift+P > "Tasks: Run Task" > "API: Run Tests"`

### 5. Use Tasks
- `Ctrl+Shift+P` → "Tasks: Run Task"
- Available tasks:
  - Docker: Start All Services
  - Docker: Stop All Services
  - Docker: Reset Database
  - Run Demo Script
  - API: Install Dependencies
  - Web: Install Dependencies
  - API: Run Tests
  - API: Run Linting
  - Web: Run Linting

## 🐛 Debugging Tips

### Python/FastAPI Debugging
- Set breakpoints by clicking in the gutter
- Use the Debug Console to evaluate expressions
- Step through code with F10 (step over) and F11 (step into)
- Inspect variables in the Variables panel

### TypeScript/React Debugging
- Set breakpoints in `.tsx` files
- Use React Developer Tools browser extension
- Debug in Chrome DevTools (automatically opens)

### Database Debugging
- Use the integrated terminal to run SQL queries
- Check Docker logs: `docker compose logs db`
- Access database directly: `docker compose exec db psql -U postgres -d suny_bridge`

## 📝 Code Snippets

### Python Snippets
- `fastapi-route` - FastAPI endpoint template
- `sqlmodel-query` - Database query template
- `pydantic-model` - Pydantic model template

### TypeScript Snippets
- `react-component` - React component template
- `nextjs-api` - Next.js API route template
- `tailwind-card` - Tailwind CSS card component

## 🔍 File Navigation

### Quick File Access
- `Ctrl+P` - Quick file open
- `Ctrl+Shift+E` - Explorer panel
- `Ctrl+Shift+F` - Global search
- `Ctrl+Shift+G` - Source control

### Multi-root Workspace
- Switch between API and Web folders in the Explorer
- Each folder has its own context for IntelliSense
- Terminal automatically opens in the correct directory

## 🚨 Troubleshooting

### Python Environment Issues
```bash
# Create virtual environment
cd api
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Node.js Issues
```bash
# Install dependencies
cd web
npm install
```

### Docker Issues
```bash
# Reset everything
docker compose down -v
docker compose up -d
```

### Extension Issues
1. Reload VS Code: `Ctrl+Shift+P` → "Developer: Reload Window"
2. Check extension status in the Extensions panel
3. Reinstall problematic extensions

## 🎉 You're Ready!

Your VS Code environment is now fully configured for SUNY Bridge development. You can:

- ✅ Debug both frontend and backend
- ✅ Run tests and linting
- ✅ Use Docker commands
- ✅ Navigate the codebase efficiently
- ✅ Get IntelliSense for Python, TypeScript, and Tailwind CSS
- ✅ Format code automatically
- ✅ Use helpful code snippets

Happy coding! 🚀


