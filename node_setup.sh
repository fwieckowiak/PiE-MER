#!/bin/bash
set -e

cd conversions

echo "=== Node.js Setup ==="

# Initialize package.json if it doesn't exist
[ -f package.json ] || npm init -y

# Function to check Node.js version
check_node_version() {
    if command -v node >/dev/null 2>&1; then
        NODE_VERSION=$(node -v | sed 's/v//' | cut -d. -f1)
        if [ "$NODE_VERSION" -ge 14 ]; then
            echo "Found Node.js $(node -v)"
            return 0
        else
            echo "Node.js $(node -v) is too old (need >= 14)"
            return 1
        fi
    else
        echo "Node.js not found in PATH"
        return 1
    fi
}

# Try current environment first
if check_node_version; then
    echo "Using current Node.js environment"
else
    echo "Searching for nvm installations..."
    
    # Common nvm locations to search
    SEARCH_PATHS=(
        "$HOME/.nvm"
        "/home/*/.nvm"
        "/Users/*/.nvm"  # macOS
        "/opt/nvm"
        "/usr/local/nvm"
    )
    
    NVM_FOUND=false
    
    for PATTERN in "${SEARCH_PATHS[@]}"; do
        for NVM_DIR in $PATTERN; do
            if [ -s "$NVM_DIR/nvm.sh" ]; then
                echo "Found nvm at: $NVM_DIR"
                export NVM_DIR
                source "$NVM_DIR/nvm.sh"
                
                # Try to use LTS
                if nvm use --lts 2>/dev/null || (nvm install --lts && nvm use --lts); then
                    if check_node_version; then
                        NVM_FOUND=true
                        break 2
                    fi
                fi
            fi
        done
    done
    
    if [ "$NVM_FOUND" = false ]; then
        echo "Could not find suitable Node.js installation"
        echo ""
        echo "Please ensure Node.js >= 14 is installed:"
        echo "  - Install via nvm: https://github.com/nvm-sh/nvm"
        echo "  - Or install Node.js directly: https://nodejs.org/"
        echo ""
        exit 1
    fi
fi

echo "Final setup: Node.js $(node -v), npm $(npm -v)"
echo "Installing puppeteer..."
npm install puppeteer
echo "Setup complete!"