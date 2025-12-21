#!/bin/bash
# Test MathForces Core Functionality
# Run this script to verify the application is working correctly

echo "========================================"
echo "MathForces - Automated Test Script"
echo "========================================"
echo ""

ERROR_COUNT=0

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Test 1: Check Python version
echo -e "${YELLOW}[TEST 1] Checking Python version...${NC}"
PYTHON_VERSION=$(python3 --version 2>&1)
if [[ $PYTHON_VERSION =~ Python\ 3\.1[0-9] ]]; then
    echo -e "${GREEN}  [PASS] $PYTHON_VERSION${NC}"
else
    echo -e "${RED}  [WARN] Requires Python 3.10+ (found: $PYTHON_VERSION)${NC}"
    ((ERROR_COUNT++))
fi

# Test 2: Check dependencies
echo -e "\n${YELLOW}[TEST 2] Checking dependencies...${NC}"
for pkg in django requests huggingface_hub Pillow; do
    if pip3 show $pkg > /dev/null 2>&1; then
        echo -e "${GREEN}  [PASS] $pkg installed${NC}"
    else
        echo -e "${RED}  [FAIL] $pkg not installed${NC}"
        ((ERROR_COUNT++))
    fi
done

# Test 3: Check database
echo -e "\n${YELLOW}[TEST 3] Checking database...${NC}"
if [ -f "db.sqlite3" ]; then
    echo -e "${GREEN}  [PASS] Database file exists${NC}"
else
    echo -e "${YELLOW}  [WARN] Database not found. Run: python3 manage.py migrate${NC}"
fi

# Test 4: Run Django checks
echo -e "\n${YELLOW}[TEST 4] Running Django system checks...${NC}"
if python3 manage.py check > /dev/null 2>&1; then
    echo -e "${GREEN}  [PASS] Django checks passed${NC}"
else
    echo -e "${RED}  [FAIL] Django checks failed${NC}"
    ((ERROR_COUNT++))
fi

# Test 5: Check migrations
echo -e "\n${YELLOW}[TEST 5] Checking migrations...${NC}"
if python3 manage.py showmigrations | grep -q "\[X\]"; then
    echo -e "${GREEN}  [PASS] Migrations applied${NC}"
else
    echo -e "${YELLOW}  [WARN] Some migrations not applied${NC}"
fi

# Test 6: Check static files
echo -e "\n${YELLOW}[TEST 6] Checking static files...${NC}"
if [ -d "static" ]; then
    CSS_COUNT=$(find static -name "*.css" | wc -l)
    JS_COUNT=$(find static -name "*.js" | wc -l)
    echo -e "${GREEN}  [PASS] Found $CSS_COUNT CSS and $JS_COUNT JS files${NC}"
else
    echo -e "${RED}  [FAIL] Static directory not found${NC}"
    ((ERROR_COUNT++))
fi

# Test 7: Check templates
echo -e "\n${YELLOW}[TEST 7] Checking templates...${NC}"
if [ -d "templates" ]; then
    HTML_COUNT=$(find templates -name "*.html" | wc -l)
    echo -e "${GREEN}  [PASS] Found $HTML_COUNT HTML templates${NC}"
else
    echo -e "${RED}  [FAIL] Templates directory not found${NC}"
    ((ERROR_COUNT++))
fi

# Test 8: Check environment variables
echo -e "\n${YELLOW}[TEST 8] Checking environment variables...${NC}"
if [ -f ".env" ]; then
    echo -e "${GREEN}  [PASS] .env file exists${NC}"
    if grep -q "HUGGINGFACE_API_KEY" .env; then
        echo -e "${GREEN}  [PASS] HuggingFace API key configured${NC}"
    else
        echo -e "${YELLOW}  [WARN] HuggingFace API key not set${NC}"
    fi
else
    echo -e "${YELLOW}  [WARN] .env file not found. Copy from .env.example${NC}"
fi

# Test 9: Check Docker files
echo -e "\n${YELLOW}[TEST 9] Checking Docker configuration...${NC}"
if [ -f "Dockerfile" ]; then
    echo -e "${GREEN}  [PASS] Dockerfile exists${NC}"
else
    echo -e "${YELLOW}  [WARN] Dockerfile not found${NC}"
fi

if [ -f "docker-compose.yml" ]; then
    echo -e "${GREEN}  [PASS] docker-compose.yml exists${NC}"
else
    echo -e "${YELLOW}  [WARN] docker-compose.yml not found${NC}"
fi

# Summary
echo -e "\n========================================"
if [ $ERROR_COUNT -eq 0 ]; then
    echo -e "${GREEN}All tests passed! ✓${NC}"
    echo -e "\n${CYAN}Ready to run:${NC}"
    echo "  python3 manage.py runserver"
else
    echo -e "${RED}Tests completed with $ERROR_COUNT error(s)${NC}"
    echo -e "\n${YELLOW}Fix errors before running the server.${NC}"
fi
echo "========================================"
