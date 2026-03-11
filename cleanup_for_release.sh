#!/bin/bash
# Jira MCP Server - Cleanup for GitHub Release
# Removes unnecessary files before publishing

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "========================================="
echo "Jira MCP Server - Release Cleanup"
echo "========================================="
echo ""

# Safety check
if [ ! -f "pyproject.toml" ] || [ ! -d "src" ]; then
    echo "ERROR: Not in jira-mcp-server directory!"
    exit 1
fi

echo "This will remove:"
echo "  - .venv/ (virtual environment)"
echo "  - __pycache__/ directories (Python bytecode)"
echo "  - *.pyc files (compiled Python)"
echo "  - *.backup files (sanitization backups)"
echo "  - test_server_direct.py (development test script)"
echo "  - CLAUDE.md (internal development guide)"
echo ""
read -p "Continue? [y/N] " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cleanup cancelled."
    exit 0
fi

echo ""
echo "Starting cleanup..."
echo ""

REMOVED=0

# 1. Remove virtual environment
if [ -d ".venv" ]; then
    echo "[1/6] Removing virtual environment..."
    rm -rf .venv
    echo "✓ Removed .venv/ ($(du -sh .venv 2>/dev/null | cut -f1 || echo 'unknown size'))"
    REMOVED=$((REMOVED + 1))
else
    echo "[1/6] .venv/ not found (already clean)"
fi

# 2. Remove __pycache__ directories
echo ""
echo "[2/6] Removing Python bytecode caches..."
PYCACHE_COUNT=$(find . -type d -name "__pycache__" | wc -l)
if [ $PYCACHE_COUNT -gt 0 ]; then
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    echo "✓ Removed ${PYCACHE_COUNT} __pycache__/ directories"
    REMOVED=$((REMOVED + PYCACHE_COUNT))
else
    echo "✓ No __pycache__/ directories found"
fi

# 3. Remove .pyc files
echo ""
echo "[3/6] Removing compiled Python files..."
PYC_COUNT=$(find . -name "*.pyc" | wc -l)
if [ $PYC_COUNT -gt 0 ]; then
    find . -name "*.pyc" -delete
    echo "✓ Removed ${PYC_COUNT} .pyc files"
    REMOVED=$((REMOVED + PYC_COUNT))
else
    echo "✓ No .pyc files found"
fi

# 4. Remove backup files
echo ""
echo "[4/6] Removing backup files..."
BACKUP_COUNT=$(find . -name "*.backup" | wc -l)
if [ $BACKUP_COUNT -gt 0 ]; then
    find . -name "*.backup" -delete
    echo "✓ Removed ${BACKUP_COUNT} .backup files"
    REMOVED=$((REMOVED + BACKUP_COUNT))
else
    echo "✓ No .backup files found"
fi

# 5. Remove development test script
echo ""
echo "[5/6] Removing development test script..."
if [ -f "test_server_direct.py" ]; then
    rm test_server_direct.py
    echo "✓ Removed test_server_direct.py"
    REMOVED=$((REMOVED + 1))
else
    echo "✓ test_server_direct.py not found"
fi

# 6. Remove CLAUDE.md (internal dev guide)
echo ""
echo "[6/6] Removing internal development guide..."
if [ -f "CLAUDE.md" ]; then
    rm CLAUDE.md
    echo "✓ Removed CLAUDE.md"
    REMOVED=$((REMOVED + 1))
else
    echo "✓ CLAUDE.md not found"
fi

echo ""
echo "========================================="
echo "Cleanup Complete!"
echo "========================================="
echo ""
echo "Removed ${REMOVED} files/directories"
echo ""

# Verify .gitignore has proper exclusions
echo "Verifying .gitignore..."
GITIGNORE_OK=true

if ! grep -q "^\.venv" .gitignore; then
    echo "⚠️  WARNING: .venv not in .gitignore (should be excluded)"
    GITIGNORE_OK=false
fi

if ! grep -q "^__pycache__" .gitignore; then
    echo "⚠️  WARNING: __pycache__ not in .gitignore (should be excluded)"
    GITIGNORE_OK=false
fi

if ! grep -q "^\.env$" .gitignore; then
    echo "⚠️  WARNING: .env not in .gitignore (should be excluded)"
    GITIGNORE_OK=false
fi

if [ "$GITIGNORE_OK" = true ]; then
    echo "✓ .gitignore looks good"
fi

echo ""
echo "========================================="
echo "Remaining Files Structure:"
echo "========================================="
echo ""

# Show clean directory structure
tree -a -L 2 -I '.git' 2>/dev/null || find . -maxdepth 2 -not -path "./.git/*" | sort

echo ""
echo "========================================="
echo "What's Included in Release:"
echo "========================================="
echo ""
echo "✅ Source Code:"
echo "   - main.py"
echo "   - src/ (server + helpers)"
echo "   - tests/"
echo ""
echo "✅ Configuration:"
echo "   - pyproject.toml"
echo "   - .env.example"
echo "   - .gitignore"
echo ""
echo "✅ Documentation:"
echo "   - README.md"
echo "   - CONTRIBUTING.md"
echo "   - LICENSE"
echo "   - docs/ (examples and quickstart)"
echo ""
echo "✅ Installation:"
echo "   - install.sh"
echo "   - sanitize_for_github.sh"
echo "   - uv.lock"
echo ""
echo "========================================="
echo "Ready for Git Commit!"
echo "========================================="
echo ""
echo "Next steps:"
echo "  1. Review git status:     git status"
echo "  2. See what changed:      git diff"
echo "  3. Add deletions:         git add -A"
echo "  4. Commit:                git commit -m 'chore: Clean up for public release'"
echo ""
echo "After sanitization + cleanup:"
echo "  git push origin main"
echo ""
