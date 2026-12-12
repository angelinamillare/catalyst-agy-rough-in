#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

# Create empty .env from template if missing (gitignored — user pastes GEMINI_API_KEY here)
if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  cp .env.example .env
fi

# Auto-bootstrap portable Node.js into .local-node/ if node is missing (zero sudo!)
if ! command -v node >/dev/null 2>&1; then
  LOCAL_NODE_DIR="$ROOT_DIR/.local-node"
  if [ ! -x "$LOCAL_NODE_DIR/bin/node" ]; then
    NODE_VER="v22.14.0"
    OS="$(uname -s)"
    ARCH="$(uname -m)"
    case "$OS" in
      Darwin) OS_TAG="darwin" ;;
      Linux)  OS_TAG="linux" ;;
      *)      echo "Please install Node.js from https://nodejs.org and re-run start.sh"; exit 1 ;;
    esac
    case "$ARCH" in
      arm64|aarch64) ARCH_TAG="arm64" ;;
      x86_64|amd64)  ARCH_TAG="x64" ;;
      *)             echo "Please install Node.js from https://nodejs.org and re-run start.sh"; exit 1 ;;
    esac
    URL="https://nodejs.org/dist/${NODE_VER}/node-${NODE_VER}-${OS_TAG}-${ARCH_TAG}.tar.gz"
    echo "Node.js not found — downloading portable Node ${NODE_VER} (${OS_TAG}-${ARCH_TAG})..."
    mkdir -p "$LOCAL_NODE_DIR"
    curl -fsSL "$URL" | tar -xz --strip-components=1 -C "$LOCAL_NODE_DIR"
  fi
  export PATH="$LOCAL_NODE_DIR/bin:$PATH"
fi

# Pick pnpm (use installed pnpm, or fall back to npx pnpm@10)
if command -v pnpm >/dev/null 2>&1; then
  PNPM_CMD="pnpm"
else
  PNPM_CMD="npx --yes pnpm@10"
fi

# Install workspace dependencies once
if [ ! -d "node_modules" ] || [ ! -d "artifacts/catalyst-summit/node_modules" ]; then
  echo "Installing Catalyst Summit dependencies..."
  CI=true $PNPM_CMD install --no-frozen-lockfile
fi

# Load local .env if present (never prints key)
if [ -f ".env" ]; then
  set -a
  # shellcheck disable=SC1091
  source ".env" || true
  set +a
fi

# Clean up child processes when stopped
cleanup() {
  kill "${API_PID:-}" "${WEB_PID:-}" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "Starting Express API (port 8080) + Python Antigravity agent (port 8090)..."
PORT=8080 $PNPM_CMD --filter @workspace/api-server run dev &
API_PID=$!

echo "Starting Vite frontend (port 22658)..."
PORT=22658 BASE_PATH=/ $PNPM_CMD --filter @workspace/catalyst-summit run dev &
WEB_PID=$!

echo "Catalyst Summit 2027 is starting at http://localhost:22658"
wait
