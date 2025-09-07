#!/bin/bash

set -e

echo "🚀 SUNY Bridge MVP Demo Setup"
echo "=============================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Create environment files if they don't exist
echo "📝 Setting up environment files..."
if [ ! -f .env ]; then
    cp env.example .env
    echo "✅ Created .env file"
fi

if [ ! -f api/.env ]; then
    cp api/env.example api/.env
    echo "✅ Created api/.env file"
fi

if [ ! -f web/.env ]; then
    cp web/env.example web/.env
    echo "✅ Created web/.env file"
fi

# Build and start services
echo "🔨 Building and starting services..."
docker compose down -v 2>/dev/null || true
docker compose build
docker compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check if services are healthy
echo "🏥 Checking service health..."
max_attempts=30
attempt=1

while [ $attempt -le $max_attempts ]; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ API is ready"
        break
    fi
    
    if [ $attempt -eq $max_attempts ]; then
        echo "❌ API failed to start after $max_attempts attempts"
        echo "📋 Checking logs..."
        docker compose logs api
        exit 1
    fi
    
    echo "⏳ Waiting for API... (attempt $attempt/$max_attempts)"
    sleep 2
    attempt=$((attempt + 1))
done

# Wait for web service
attempt=1
while [ $attempt -le $max_attempts ]; do
    if curl -s http://localhost:3000 > /dev/null 2>&1; then
        echo "✅ Web app is ready"
        break
    fi
    
    if [ $attempt -eq $max_attempts ]; then
        echo "❌ Web app failed to start after $max_attempts attempts"
        echo "📋 Checking logs..."
        docker compose logs web
        exit 1
    fi
    
    echo "⏳ Waiting for Web app... (attempt $attempt/$max_attempts)"
    sleep 2
    attempt=$((attempt + 1))
done

echo ""
echo "🎉 SUNY Bridge MVP is ready!"
echo "=============================="
echo ""
echo "🌐 Web Application: http://localhost:3000"
echo "🔧 API Documentation: http://localhost:8000/docs"
echo "🗄️  Database: localhost:5432 (postgres/postgres)"
echo ""
echo "📋 Example API Calls:"
echo ""

# Test the API with sample data
echo "🧪 Testing API endpoints..."

# Test health endpoint
echo "1. Health Check:"
curl -s http://localhost:8000/health | jq '.' || echo "Health check failed"

echo ""
echo "2. Parse Sample Transcript:"
curl -s -X POST http://localhost:8000/api/transcripts/parse \
  -H "Content-Type: application/json" \
  -d '{
    "transcript_text": "FALL 2022\nCIS 101 Introduction to Computer Information Systems 3.0 A\nMAT 125 Calculus I 4.0 B+\nENG 101 English Composition I 3.0 A-"
  }' | jq '.' || echo "Parse test failed"

echo ""
echo "3. Get Programs for SBU:"
curl -s "http://localhost:8000/api/programs?school=SBU" | jq '.' || echo "Programs test failed"

echo ""
echo "4. Generate Transfer Plan (requires transcript_id from step 2):"
echo "   First parse a transcript, then use the transcript_id in the plan request"
echo ""

echo "🎯 Demo Instructions:"
echo "===================="
echo "1. Open http://localhost:3000 in your browser"
echo "2. Click 'Start Planning Your Transfer'"
echo "3. Paste the sample transcript from api/app/tests/fixtures/transcript_fsc_cs.txt"
echo "4. Select FSC as source school and SBU as target school"
echo "5. Select Computer Science program"
echo "6. Review the transfer plan results"
echo ""

echo "🧪 Running Tests:"
echo "================="
echo "To run the test suite:"
echo "  docker compose exec api python -m pytest"
echo ""

echo "📊 Sample Transcripts:"
echo "====================="
echo "CS Student: api/app/tests/fixtures/transcript_fsc_cs.txt"
echo "Business Student: api/app/tests/fixtures/transcript_fsc_bus.txt"
echo ""

echo "🛑 To Stop Services:"
echo "===================="
echo "  docker compose down"
echo ""

echo "🔄 To Reset Everything:"
echo "======================="
echo "  docker compose down -v"
echo "  docker compose up -d"
echo ""

echo "✅ Demo setup complete! Happy testing! 🎉"


