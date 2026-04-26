#!/bin/bash

# Complete evaluation script - generates all metrics for university essay

echo ""
echo "================================================================================"
echo "  NORWEGIAN EDUCATIONAL REGULATIONS RAG SYSTEM - EVALUATION METRICS GENERATOR"
echo "================================================================================"
echo ""

# Check if backend is running
echo "Checking if backend is running..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✓ Backend is running"
else
    echo "✗ Backend is not running!"
    echo ""
    echo "Please start the backend first:"
    echo "  cd backend"
    echo "  source venv/bin/activate"
    echo "  uvicorn app.main:app --reload"
    echo ""
    exit 1
fi

echo ""
echo "================================================================================"
echo "STEP 1: Getting Dataset Statistics"
echo "================================================================================"
echo ""

python get_dataset_stats.py

echo ""
echo "================================================================================"
echo "STEP 2: Running Test Queries (this may take 30-60 seconds)"
echo "================================================================================"
echo ""

python run_test_queries.py

echo ""
echo "================================================================================"
echo "STEP 3: Generating Comprehensive Evaluation Report"
echo "================================================================================"
echo ""

python generate_essay_report.py

echo ""
echo "================================================================================"
echo "✓ EVALUATION COMPLETE!"
echo "================================================================================"
echo ""
echo "Generated files:"
echo "  - metrics_log.jsonl         (raw query logs)"
echo "  - evaluation_report.json    (structured report data)"
echo ""
echo "Next steps:"
echo "  1. Review the console output above"
echo "  2. Open evaluation_report.json for structured data"
echo "  3. Copy the metrics into your university essay"
echo ""
echo "To run again: ./generate_all_metrics.sh"
echo ""

