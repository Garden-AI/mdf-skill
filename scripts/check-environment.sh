#!/bin/bash
# MDF Publishing Environment Check Script
#
# Validates that the environment is properly configured for MDF dataset publishing.
# Checks Python version, virtual environment, packages, and Globus Connect status.
#
# Usage: ./check-environment.sh
# Exit codes: 0 = all checks passed, 1 = one or more checks failed

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Counters
PASSED=0
FAILED=0
WARNINGS=0

echo "=================================================="
echo "MDF Publishing Environment Check"
echo "=================================================="
echo ""

# Check 1: Python version
echo "[1/7] Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

    if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 5 ]; then
        echo -e "${GREEN}✓${NC} Python $PYTHON_VERSION (meets requirement: 3.5+)"
        ((PASSED++))
    else
        echo -e "${RED}✗${NC} Python $PYTHON_VERSION (need 3.5 or higher)"
        ((FAILED++))
    fi
else
    echo -e "${RED}✗${NC} Python 3 not found"
    ((FAILED++))
fi

# Check 2: Virtual environment
echo ""
echo "[2/7] Checking virtual environment..."
if [ -n "$VIRTUAL_ENV" ]; then
    echo -e "${GREEN}✓${NC} Virtual environment active: $VIRTUAL_ENV"
    ((PASSED++))
elif [ -n "$POETRY_ACTIVE" ]; then
    echo -e "${GREEN}✓${NC} Poetry environment active"
    ((PASSED++))
else
    echo -e "${YELLOW}⚠${NC} No virtual environment detected"
    echo "  Recommendation: Create a venv, poetry, or uv environment"
    ((WARNINGS++))
fi

# Check 3: mdf_connect_client package
echo ""
echo "[3/7] Checking mdf_connect_client package..."
if python3 -c "import mdf_connect_client" 2>/dev/null; then
    MDF_VERSION=$(python3 -c "import mdf_connect_client; print(mdf_connect_client.__version__)" 2>/dev/null || echo "unknown")
    echo -e "${GREEN}✓${NC} mdf_connect_client installed (version: $MDF_VERSION)"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} mdf_connect_client not installed"
    echo "  Install with: pip install mdf_connect_client"
    ((FAILED++))
fi

# Check 4: globus-sdk package
echo ""
echo "[4/7] Checking globus-sdk package..."
if python3 -c "import globus_sdk" 2>/dev/null; then
    GLOBUS_VERSION=$(python3 -c "import globus_sdk; print(globus_sdk.__version__)" 2>/dev/null || echo "unknown")
    echo -e "${GREEN}✓${NC} globus-sdk installed (version: $GLOBUS_VERSION)"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} globus-sdk not installed"
    echo "  Install with: pip install globus-sdk"
    ((FAILED++))
fi

# Check 5: Globus Connect Personal
echo ""
echo "[5/7] Checking Globus Connect Personal..."
if ps aux | grep -i "[g]lobusconnect" > /dev/null; then
    echo -e "${GREEN}✓${NC} Globus Connect Personal is running"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Globus Connect Personal not running"
    echo "  Start Globus Connect Personal before publishing"
    ((FAILED++))
fi

# Check 6: Globus credentials
echo ""
echo "[6/7] Checking Globus credentials..."
if [ -d "$HOME/.globus" ]; then
    if [ -f "$HOME/.globus/auth_tokens.json" ]; then
        echo -e "${GREEN}✓${NC} Globus credentials found"
        ((PASSED++))
    else
        echo -e "${YELLOW}⚠${NC} Globus directory exists but no auth tokens"
        echo "  You'll be prompted to authenticate on first use"
        ((WARNINGS++))
    fi
else
    echo -e "${YELLOW}⚠${NC} No Globus credentials found"
    echo "  You'll be prompted to authenticate on first use"
    ((WARNINGS++))
fi

# Check 7: Internet connectivity
echo ""
echo "[7/7] Checking internet connectivity..."
if curl -s --max-time 5 https://www.globus.org > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} Internet connection to Globus services"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Cannot reach Globus services"
    echo "  Check your internet connection"
    ((FAILED++))
fi

# Summary
echo ""
echo "=================================================="
echo "Summary"
echo "=================================================="
echo -e "${GREEN}Passed:${NC}   $PASSED"
echo -e "${YELLOW}Warnings:${NC} $WARNINGS"
echo -e "${RED}Failed:${NC}   $FAILED"
echo ""

if [ $FAILED -eq 0 ]; then
    if [ $WARNINGS -eq 0 ]; then
        echo -e "${GREEN}✓ Environment is ready for MDF publishing${NC}"
        exit 0
    else
        echo -e "${YELLOW}⚠ Environment mostly ready (check warnings above)${NC}"
        exit 0
    fi
else
    echo -e "${RED}✗ Please fix failed checks before publishing${NC}"
    echo ""
    echo "Quick fixes:"
    if ! command -v python3 &> /dev/null || [ "$PYTHON_MAJOR" -lt 3 ] || [ "$PYTHON_MINOR" -lt 5 ]; then
        echo "  - Install Python 3.5+: brew install python@3.11 (macOS)"
    fi
    if [ -z "$VIRTUAL_ENV" ] && [ -z "$POETRY_ACTIVE" ]; then
        echo "  - Create venv: python3 -m venv .venv && source .venv/bin/activate"
    fi
    if ! python3 -c "import mdf_connect_client" 2>/dev/null; then
        echo "  - Install MDF client: pip install mdf_connect_client"
    fi
    if ! python3 -c "import globus_sdk" 2>/dev/null; then
        echo "  - Install Globus SDK: pip install globus-sdk"
    fi
    if ! ps aux | grep -i "[g]lobusconnect" > /dev/null; then
        echo "  - Start Globus Connect Personal application"
    fi
    exit 1
fi
