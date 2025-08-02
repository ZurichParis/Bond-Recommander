#!/bin/bash

# Development startup script for Bond Recommender

echo "🚀 Starting Bond Recommender in Development Mode"
echo "================================================"

# Check if CSV file exists
if [ ! -f "RFQ_Data_Challenge_HEC.csv" ]; then
    echo "❌ Error: RFQ_Data_Challenge_HEC.csv not found!"
    echo "Please ensure the CSV file is in the project root directory."
    exit 1
fi

# Create data directory if it doesn't exist
mkdir -p data

echo "📊 CSV file found: $(wc -l < RFQ_Data_Challenge_HEC.csv) lines"
echo "🐳 Building and starting Docker container..."

# Build and start with docker-compose
docker-compose up --build -d

echo ""
echo "✅ Container started successfully!"
echo "🌐 Application URL: http://localhost:8501"
echo ""
echo "📝 Development Features:"
echo "  • Live code reloading enabled"
echo "  • CSV data mounted from host"
echo "  • Source code mounted for editing"
echo ""
echo "🔧 Useful commands:"
echo "  • View logs: docker-compose logs -f"
echo "  • Stop:      docker-compose down"
echo "  • Restart:   docker-compose restart"
echo ""
echo "Opening application in browser..."

# Wait a moment for container to start
sleep 3

# Try to open in browser (works on macOS and most Linux)
if command -v open >/dev/null 2>&1; then
    open http://localhost:8501
elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open http://localhost:8501
else
    echo "Please open http://localhost:8501 in your browser"
fi