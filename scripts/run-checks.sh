#!/bin/bash
# Script to run all quality checks locally before pushing

set -e

echo "==================================="
echo "Running SecuBot Quality Checks"
echo "==================================="

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo -e "${YELLOW}Warning: No virtual environment detected${NC}"
    echo "Consider running: source venv/bin/activate"
fi

# Function to run check
run_check() {
    echo ""
    echo -e "${YELLOW}→ $1${NC}"
    if $2; then
        echo -e "${GREEN}✓ $1 passed${NC}"
        return 0
    else
        echo -e "${RED}✗ $1 failed${NC}"
        return 1
    fi
}

FAILED=0

# Formatting checks
run_check "Black formatting" "black --check src/ tests/" || FAILED=1
run_check "isort import sorting" "isort --check-only src/ tests/" || FAILED=1

# Linting
run_check "Flake8 linting" "flake8 src/ tests/" || FAILED=1

# Type checking (non-blocking)
echo ""
echo -e "${YELLOW}→ MyPy type checking (non-blocking)${NC}"
mypy src/ || echo -e "${YELLOW}⚠ MyPy found issues (non-blocking)${NC}"

# Security scanning
run_check "Bandit security scan" "bandit -r src/" || FAILED=1
run_check "Safety vulnerability check" "safety check" || FAILED=1

# Tests
run_check "Pytest unit tests" "pytest --verbose --cov=src --cov-report=term-missing" || FAILED=1

# Summary
echo ""
echo "==================================="
if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All checks passed!${NC}"
    echo "==================================="
    exit 0
else
    echo -e "${RED}✗ Some checks failed${NC}"
    echo "==================================="
    exit 1
fi
