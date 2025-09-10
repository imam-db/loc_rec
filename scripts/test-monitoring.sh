#!/bin/bash

echo "Testing Location Intelligence Monitoring System"
echo "============================================="

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/../backend"

cd "$BACKEND_DIR"

echo ""
echo "Current directory: $(pwd)"
echo ""

echo "Running simple monitoring tests (no server required)..."
python test_monitoring_simple.py

echo ""
echo "============================================="
echo ""
echo "To run full monitoring tests (requires running server):"
echo "1. Start the backend server in another terminal:"
echo "   cd backend"
echo "   uvicorn app.main:app --reload"
echo ""
echo "2. Then run the full test:"
echo "   python test_monitoring_system.py"
echo ""