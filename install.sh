#!/bin/bash
# Jira MCP Server - Quick Install Script
# Installs to isolated Python virtual environment

set -e

INSTALL_DIR="${HOME}/jira-mcp-server"
REPO_URL="https://github.com/YOUR_USERNAME/jira-mcp-server.git"

echo "========================================="
echo "Jira MCP Server - Quick Install"
echo "========================================="
echo ""
echo "This script will:"
echo "  1. Clone the repository to ${INSTALL_DIR}"
echo "  2. Create an isolated Python virtual environment"
echo "  3. Install all dependencies"
echo "  4. Set up configuration template"
echo ""
read -p "Continue? [y/N] " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Installation cancelled."
    exit 0
fi

echo ""
echo "[1/5] Checking prerequisites..."

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is required but not found."
    echo "Please install Python 3.10 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✓ Python ${PYTHON_VERSION} found"

# Check Git
if ! command -v git &> /dev/null; then
    echo "ERROR: Git is required but not found."
    echo "Please install Git."
    exit 1
fi
echo "✓ Git found"

# Detect package manager preference (uv or pip)
if command -v uv &> /dev/null; then
    PKG_MANAGER="uv"
    echo "✓ uv found (recommended)"
else
    PKG_MANAGER="pip"
    echo "✓ pip found (using standard Python venv)"
    echo "  TIP: Install 'uv' for faster dependency management:"
    echo "       curl -LsSf https://astral.sh/uv/install.sh | sh"
fi

echo ""
echo "[2/5] Cloning repository..."

# Remove existing directory if it exists
if [ -d "$INSTALL_DIR" ]; then
    echo "WARNING: ${INSTALL_DIR} already exists"
    read -p "Remove and reinstall? [y/N] " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf "$INSTALL_DIR"
    else
        echo "Installation cancelled."
        exit 0
    fi
fi

git clone "$REPO_URL" "$INSTALL_DIR"
cd "$INSTALL_DIR"
echo "✓ Repository cloned to ${INSTALL_DIR}"

echo ""
echo "[3/5] Creating isolated Python virtual environment..."

if [ "$PKG_MANAGER" = "uv" ]; then
    # uv automatically creates and manages .venv
    uv sync
    echo "✓ Virtual environment created with uv (.venv)"
else
    # Standard Python venv
    python3 -m venv .venv
    source .venv/bin/activate
    pip install --upgrade pip
    pip install -e .
    echo "✓ Virtual environment created (.venv)"
fi

echo ""
echo "[4/5] Setting up configuration..."

if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ .env configuration file created"
else
    echo "✓ .env already exists (not overwriting)"
fi

echo ""
echo "[5/5] Installation complete!"

echo ""
echo "========================================="
echo "✅ Installation Successful!"
echo "========================================="
echo ""
echo "Installation directory: ${INSTALL_DIR}"
echo "Python virtual environment: ${INSTALL_DIR}/.venv"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "NEXT STEPS:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Get your Jira API Token:"
echo "   → Go to: https://id.atlassian.com/manage-profile/security/api-tokens"
echo "   → Click 'Create API token'"
echo "   → Copy the generated token"
echo ""
echo "2. Configure your credentials:"
echo "   → Edit: ${INSTALL_DIR}/.env"
echo "   → Set: JIRA_URL, JIRA_EMAIL, JIRA_TOKEN"
echo ""
echo "   Example:"
echo "     JIRA_URL=https://your-company.atlassian.net"
echo "     JIRA_EMAIL=your-email@company.com"
echo "     JIRA_TOKEN=your-api-token-here"
echo ""
echo "3. Add to Claude Code configuration:"
echo ""
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    CONFIG_FILE="~/Library/Application Support/Claude/claude_desktop_config.json"
    echo "   → Edit: ${CONFIG_FILE}"
else
    # Linux
    CONFIG_FILE="~/.config/claude/mcpServers.json"
    echo "   → Edit: ${CONFIG_FILE}"
fi
echo ""
echo "   → Add this configuration:"
echo ""
cat <<'EOF'
   {
     "mcpServers": {
       "jira": {
         "command": "YOUR_PACKAGE_MANAGER",
         "args": [
           "--directory",
           "INSTALL_DIR_FULL_PATH",
           "run",
           "python",
           "main.py"
         ],
         "env": {
           "JIRA_URL": "${JIRA_URL}",
           "JIRA_EMAIL": "${JIRA_EMAIL}",
           "JIRA_TOKEN": "${JIRA_TOKEN}",
           "PYTHONUNBUFFERED": "1"
         }
       }
     }
   }
EOF

echo ""
echo "   Replace:"
if [ "$PKG_MANAGER" = "uv" ]; then
    echo "     YOUR_PACKAGE_MANAGER → uv"
else
    echo "     YOUR_PACKAGE_MANAGER → ${INSTALL_DIR}/.venv/bin/python"
    echo "     (and remove 'run' from args)"
fi
echo "     INSTALL_DIR_FULL_PATH → ${INSTALL_DIR}"
echo ""
echo "4. Restart Claude Code/Desktop"
echo ""
echo "5. Test the installation:"
echo "   → Ask Claude: 'Show me my Jira tickets'"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "TROUBLESHOOTING:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "If Claude can't find Jira tools:"
echo "  → Check Claude Code logs for errors"
echo "  → Verify .env file has correct credentials"
echo "  → Ensure paths in claude config are ABSOLUTE (no ~)"
echo ""
echo "Test the server manually:"
if [ "$PKG_MANAGER" = "uv" ]; then
    echo "  cd ${INSTALL_DIR}"
    echo "  uv run python main.py"
else
    echo "  cd ${INSTALL_DIR}"
    echo "  source .venv/bin/activate"
    echo "  python main.py"
fi
echo ""
echo "Full documentation: ${INSTALL_DIR}/README.md"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
