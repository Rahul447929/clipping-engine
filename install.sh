#!/usr/bin/env bash
# Install Eyes, the clipping agent, on your own Mac, connected to YOUR Claude account.
#
#   curl -fsSL https://raw.githubusercontent.com/Rahul447929/clipping-engine/phase3/prompt-library/install.sh | bash
#
# Eyes runs entirely on this Mac. Every Claude call it makes goes through the
# Claude Code that is signed in here, so it uses your Claude plan, never the
# person who shared the link. At the end Claude's own sign-in page opens in your
# browser and asks you to approve. Nothing is installed without asking first.
set -euo pipefail

REPO_URL="https://github.com/Rahul447929/clipping-engine.git"
BRANCH="${EYES_BRANCH:-phase3/prompt-library}"
DIR="${EYES_DIR:-$HOME/eyes}"
MODEL="llama3.2:3b"
POT_VERSION="2.0.2"
POT_DIR="$HOME/.local/share/clipping-engine/pot-provider"

say() { printf '\n\033[1m%s\033[0m\n' "$*"; }
ask() {  # ask "question" -> 0 for yes; reads the keyboard even when piped from curl
  local answer
  printf '%s [y/N] ' "$1"
  read -r answer </dev/tty || answer=""
  [[ "$answer" =~ ^[Yy] ]]
}
have() { command -v "$1" >/dev/null 2>&1; }

[[ "$(uname)" == "Darwin" ]] || { echo "Eyes runs on macOS only."; exit 1; }
[[ "$(uname -m)" == "arm64" ]] || echo "Note: Eyes is built for Apple Silicon (M1 or later); it may be slow here."

say "1/6  Homebrew"
if ! have brew; then
  if ask "Homebrew (the Mac package manager) is missing. Install it from brew.sh?"; then
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    eval "$(/opt/homebrew/bin/brew shellenv 2>/dev/null || true)"
  else
    echo "Eyes needs Homebrew. Install it from https://brew.sh and run this again."; exit 1
  fi
fi

say "2/6  Tools: uv (Python), ffmpeg (video), Node (YouTube), Ollama (local model), git"
missing=()
for tool in uv ffmpeg node ollama git; do have "$tool" || missing+=("$tool"); done
if ((${#missing[@]})); then
  if ask "Install with Homebrew: ${missing[*]}?"; then brew install "${missing[@]}"; else echo "Eyes needs them."; exit 1; fi
else
  echo "All there."
fi

say "3/6  Eyes itself"
if [[ -d "$DIR/.git" ]]; then
  git -C "$DIR" fetch --quiet origin "$BRANCH" && git -C "$DIR" checkout --quiet "$BRANCH" && git -C "$DIR" pull --quiet --ff-only
  echo "Updated $DIR"
else
  git clone --quiet --branch "$BRANCH" "$REPO_URL" "$DIR"
  echo "Downloaded to $DIR"
fi
(cd "$DIR" && uv sync --quiet)

say "4/6  The local model (finds candidate moments for free, on this Mac)"
brew services start ollama >/dev/null 2>&1 || true
if ollama list 2>/dev/null | grep -q "^$MODEL"; then
  echo "$MODEL is there."
elif ask "Download $MODEL with Ollama (about 2 GB)?"; then
  ollama pull "$MODEL"
else
  echo "Skipped. Eyes needs it for talk clips; music drops work without it. Later: ollama pull $MODEL"
fi

say "5/6  YouTube helper (lets YouTube serve sharp 720p+ streams)"
if [[ -f "$POT_DIR/bgutil-ytdlp-pot-provider-$POT_VERSION/server/build/main.js" ]]; then
  echo "Installed."
elif ask "Install the proof-of-origin token helper (bgutil-ytdlp-pot-provider $POT_VERSION, about 60 MB with its packages)?"; then
  mkdir -p "$POT_DIR"
  curl -fsSL "https://github.com/Brainicism/bgutil-ytdlp-pot-provider/archive/refs/tags/$POT_VERSION.tar.gz" | tar -xz -C "$POT_DIR"
  (cd "$POT_DIR/bgutil-ytdlp-pot-provider-$POT_VERSION/server" && npm ci --silent && npx --yes tsc)
else
  echo "Skipped. Some YouTube videos will be refused above 360p."
fi

say "6/6  Connect YOUR Claude"
if ! have claude; then
  if ask "Claude Code is missing. Install it with Anthropic's official installer?"; then
    curl -fsSL https://claude.ai/install.sh | bash
    export PATH="$HOME/.local/bin:$PATH"
  else
    echo "Eyes needs Claude Code to judge and edit clips."; exit 1
  fi
fi
if claude auth status --json 2>/dev/null | grep -q '"loggedIn": *true'; then
  echo "Claude Code is already signed in on this Mac. Eyes will use that account."
  echo "To use a different account: claude auth logout && claude auth login"
else
  echo "Claude's sign-in page will open in your browser. Approve it with YOUR account:"
  echo "Eyes will then use your own Claude plan."
  claude auth login </dev/tty
fi

cat <<EOF

Done. Start Eyes any time with:

    cd "$DIR" && uv run python -m clipper.app

then open http://localhost:8765, paste a video link and press Start.
Only paste videos you have the right to clip (your own, a clipping campaign's,
or Creative Commons). Eyes never posts anything; you approve every clip.
EOF
