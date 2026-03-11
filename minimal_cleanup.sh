#!/bin/bash
# Jira MCP Server - Minimal Cleanup for End Users
# Keep ONLY what users need to install and run

set -e

cd "$(dirname "${BASH_SOURCE[0]}")"

echo "========================================="
echo "Minimal Cleanup - User-Focused Release"
echo "========================================="
echo ""
echo "Removing EVERYTHING except:"
echo "  ✅ Source code (main.py, src/)"
echo "  ✅ README.md (documentation)"
echo "  ✅ LICENSE"
echo "  ✅ install.sh (installation)"
echo "  ✅ pyproject.toml + uv.lock (dependencies)"
echo "  ✅ .env.example (configuration template)"
echo "  ✅ .gitignore"
echo ""
echo "Removing (not needed by users):"
echo "  ❌ CONTRIBUTING.md (for contributors)"
echo "  ❌ CLAUDE.md (for developers)"
echo "  ❌ docs/ (extra documentation)"
echo "  ❌ tests/ (for developers)"
echo "  ❌ test_server_direct.py (dev script)"
echo "  ❌ sanitize_for_github.sh (maintainer tool)"
echo "  ❌ .venv/ (auto-generated)"
echo "  ❌ __pycache__/ (auto-generated)"
echo "  ❌ *.backup files"
echo ""
read -p "Continue? [y/N] " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cancelled."
    exit 0
fi

echo ""

# Remove contributor/dev files
[ -f "CONTRIBUTING.md" ] && rm CONTRIBUTING.md && echo "✓ CONTRIBUTING.md"
[ -f "CLAUDE.md" ] && rm CLAUDE.md && echo "✓ CLAUDE.md"
[ -f "test_server_direct.py" ] && rm test_server_direct.py && echo "✓ test_server_direct.py"
[ -f "sanitize_for_github.sh" ] && rm sanitize_for_github.sh && echo "✓ sanitize_for_github.sh"

# Remove docs directory
[ -d "docs" ] && rm -rf docs && echo "✓ docs/"

# Remove tests directory
[ -d "tests" ] && rm -rf tests && echo "✓ tests/"

# Remove virtual environment
[ -d ".venv" ] && rm -rf .venv && echo "✓ .venv/"

# Remove Python bytecode
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null && echo "✓ __pycache__/"
find . -name "*.pyc" -delete 2>/dev/null && echo "✓ *.pyc"

# Remove backup files
find . -name "*.backup" -delete 2>/dev/null && echo "✓ *.backup"

echo ""
echo "========================================="
echo "✅ Minimal Release Ready!"
echo "========================================="
echo ""
echo "Final structure:"
echo ""
tree -L 2 -a -I '.git' 2>/dev/null || ls -la

echo ""
echo "What's included:"
echo "  📦 Source code:        main.py, src/"
echo "  📖 Documentation:      README.md"
echo "  ⚖️  License:            LICENSE"
echo "  🚀 Installation:       install.sh"
echo "  ⚙️  Configuration:      pyproject.toml, uv.lock, .env.example, .gitignore"
echo ""
echo "Size: $(du -sh . | cut -f1)"
echo ""
echo "Next: git add -A && git commit -m 'chore: Minimal release - users only'"
