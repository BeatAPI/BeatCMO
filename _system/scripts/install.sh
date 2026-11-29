#!/usr/bin/env bash
# ============================================================================
# install.sh - BeatCMO Installer
# ============================================================================
# Installs the BeatAPI Marketing skill suite into Claude Code's skill directory.
# Skills are discovered dynamically from <repo>/skills/*/SKILL.md — no
# hardcoded roster.
#
# Source layout:                       Installed layout:
#   <repo>/                              $INSTALL_HOME/
#     _system/                             _system/          (<skill>/../../_system)
#     skills/<name>/SKILL.md               skills/_system/   (copy: the path models write)
#                                          skills/<name>/SKILL.md
#
# Usage:
#   ./install.sh                Install full skill suite
#   ./install.sh --no-creative  Skip the /creative media generation skill
#
# Environment:
#   BEATCMO_INSTALL_HOME  Override the install root (default: ~/.claude)
# ============================================================================
set -euo pipefail

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"        # repo root
SOURCE_SKILLS_DIR="$REPO_ROOT/skills"
SOURCE_SYSTEM_DIR="$REPO_ROOT/_system"
INSTALL_HOME="${BEATCMO_INSTALL_HOME:-$HOME/.claude}"
SKILLS_DIR="$INSTALL_HOME/skills"
SYSTEM_DIR="$INSTALL_HOME/_system"   # beside skills/, so <skill>/../../_system resolves
SYSTEM_COPY_DIR="$SKILLS_DIR/_system" # models often rewrite that path as skills/_system
SKIP_CREATIVE=false
VERSION="1.0.1"

CREATIVE_SKILLS=("creative")

# ---------------------------------------------------------------------------
# Parse arguments
# ---------------------------------------------------------------------------
while [[ $# -gt 0 ]]; do
  case "$1" in
    --no-creative|--claude-only)
      SKIP_CREATIVE=true
      shift
      ;;
    --help|-h)
      echo "Usage: $0 [--no-creative]"
      echo ""
      echo "Options:"
      echo "  --no-creative  Skip AI media generation skills (${CREATIVE_SKILLS[*]})"
      echo "  --help         Show this help message"
      exit 0
      ;;
    *)
      echo "Error: Unknown option '$1'"
      echo "Run '$0 --help' for usage."
      exit 1
      ;;
  esac
done

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
BOLD="\033[1m"
GREEN="\033[0;32m"
YELLOW="\033[0;33m"
CYAN="\033[0;36m"
RESET="\033[0m"

info()    { echo -e "${CYAN}[info]${RESET}  $1"; }
success() { echo -e "${GREEN}[done]${RESET}  $1"; }
warn()    { echo -e "${YELLOW}[warn]${RESET}  $1"; }

copy_tree() {
  local src="$1"
  local dst="$2"
  if command -v rsync &>/dev/null; then
    rsync -a --exclude='.DS_Store' --exclude='.git' "$src/" "$dst/"
  else
    cp -R "$src/" "$dst/"
    find "$dst" -name '.DS_Store' -delete 2>/dev/null || true
  fi
}

is_creative_skill() {
  local name="$1"
  for r in "${CREATIVE_SKILLS[@]}"; do
    [[ "$name" == "$r" ]] && return 0
  done
  return 1
}

# ---------------------------------------------------------------------------
# Banner
# ---------------------------------------------------------------------------
echo ""
echo -e "${BOLD}  BeatCMO v${VERSION} Installer${RESET}"
echo -e "  ───────────────────────────────────────"
echo ""
info "Source:  $REPO_ROOT"
info "Target:  $SKILLS_DIR"
if $SKIP_CREATIVE; then
  warn "Mode:    Text/research only (creative skill excluded)"
else
  info "Mode:    Full suite"
fi
echo ""

# ---------------------------------------------------------------------------
# Validate source tree
# ---------------------------------------------------------------------------
if [[ ! -f "$SOURCE_SYSTEM_DIR/brand-memory.md" ]]; then
  echo "Error: Cannot find _system/brand-memory.md under $REPO_ROOT"
  echo "Run this script from inside the BeatCMO repo."
  exit 1
fi

# ---------------------------------------------------------------------------
# Discover skills dynamically (any skills/*/SKILL.md)
# ---------------------------------------------------------------------------
SKILLS=()
if [[ -d "$SOURCE_SKILLS_DIR" ]]; then
  while IFS= read -r skill_md; do
    SKILLS+=("$(basename "$(dirname "$skill_md")")")
  done < <(find "$SOURCE_SKILLS_DIR" -mindepth 2 -maxdepth 2 -name 'SKILL.md' | sort)
fi

if [[ ${#SKILLS[@]} -eq 0 ]]; then
  warn "No skills found under $SOURCE_SKILLS_DIR (installing _system only)."
fi

# ---------------------------------------------------------------------------
# Install system files
# ---------------------------------------------------------------------------
info "Installing system files..."
for dir in "$SYSTEM_DIR" "$SYSTEM_COPY_DIR"; do
  mkdir -p "$dir"
  copy_tree "$SOURCE_SYSTEM_DIR" "$dir"
  [[ -f "$REPO_ROOT/LICENSE" ]] && cp "$REPO_ROOT/LICENSE" "$dir/LICENSE"
  chmod +x "$dir/scripts/"*.sh "$dir/scripts/"*.py 2>/dev/null || true
done
success "_system/ ($(find "$SYSTEM_DIR" -type f | wc -l | tr -d ' ') files)"

# ---------------------------------------------------------------------------
# Install skills
# ---------------------------------------------------------------------------
INSTALLED_COUNT=0
SKIPPED_COUNT=0
for skill in "${SKILLS[@]+"${SKILLS[@]}"}"; do
  if $SKIP_CREATIVE && is_creative_skill "$skill"; then
    warn "Skipping $skill (--no-creative)"
    SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
    continue
  fi
  info "Installing skill: $skill"
  mkdir -p "$SKILLS_DIR/$skill"
  copy_tree "$SOURCE_SKILLS_DIR/$skill" "$SKILLS_DIR/$skill"
  if [[ -f "$REPO_ROOT/LICENSE" && ! -f "$SKILLS_DIR/$skill/LICENSE" ]]; then
    cp "$REPO_ROOT/LICENSE" "$SKILLS_DIR/$skill/LICENSE"
  fi
  chmod +x "$SKILLS_DIR/$skill/scripts/"*.sh "$SKILLS_DIR/$skill/scripts/"*.py "$SKILLS_DIR/$skill/scripts/"*.mjs 2>/dev/null || true
  INSTALLED_COUNT=$((INSTALLED_COUNT + 1))
  success "$skill/"
done

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
echo ""
echo -e "${BOLD}  Installation Complete${RESET}"
echo -e "  ─────────────────────"
echo ""
success "$INSTALLED_COUNT skills installed"
if [[ "$SKIPPED_COUNT" -gt 0 ]]; then
  warn "$SKIPPED_COUNT skills skipped (--no-creative)"
fi
success "Skills: $SKILLS_DIR"
success "System: $SYSTEM_DIR"
echo ""

if [[ -z "${BEATAPI_API_KEY:-}" ]]; then
  warn "BEATAPI_API_KEY not found in environment."
  warn "All 29 specialist skills (+ /start-here control plane) run at baseline without a key."
  warn "Add one BEATAPI_API_KEY to unlock live web search/read, SEO data, 20+ social platforms, and AI creative:"
  warn "  export BEATAPI_API_KEY=sk-your-key-here   # https://beatapi.io/dashboard/apikeys"
  echo ""
fi

echo -e "  Run ${CYAN}doctor.sh${RESET} to verify your installation."
echo ""
