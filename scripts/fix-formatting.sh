#!/bin/bash
# Script to auto-fix formatting issues

set -e

echo "==================================="
echo "Auto-fixing code formatting"
echo "==================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}→ Running Black formatter${NC}"
black src/ tests/
echo -e "${GREEN}✓ Black formatting applied${NC}"

echo ""
echo -e "${YELLOW}→ Running isort${NC}"
isort src/ tests/
echo -e "${GREEN}✓ Import sorting applied${NC}"

echo ""
echo "==================================="
echo -e "${GREEN}✓ Formatting complete!${NC}"
echo "==================================="
echo ""
echo "Now run: ./scripts/run-checks.sh"
