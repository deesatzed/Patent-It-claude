#!/usr/bin/env bash
# ============================================================
# Patent Copilot — Claude Code Installer
# Installs the patent copilot skill, slash commands, and scripts
# into your Claude Code environment and current project.
#
# Usage:
#   ./install.sh                    # install commands + skill globally, scripts into cwd
#   ./install.sh --global           # same as above (explicit)
#   ./install.sh /path/to/project   # install scripts into target project
# ============================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:-$(pwd)}"

if [[ "$1" == "--global" ]]; then
    TARGET="$(pwd)"
fi

echo ""
echo "=================================================="
echo "  PATENT COPILOT — CLAUDE CODE INSTALLER"
echo "=================================================="
echo ""
echo "Source:  $SCRIPT_DIR"
echo "Target:  $TARGET"
echo ""

# ── 1. Skill → ~/.claude/skills/patent-copilot/ ──────────
SKILL_DST="$HOME/.claude/skills/patent-copilot"
mkdir -p "$SKILL_DST"
cp "$SCRIPT_DIR/skill/SKILL.md" "$SKILL_DST/SKILL.md"
echo "  [OK] Skill: ~/.claude/skills/patent-copilot/SKILL.md"

# ── 2. Slash Commands → ~/.claude/commands/patent/ ───────
COMMANDS_DST="$HOME/.claude/commands/patent"
mkdir -p "$COMMANDS_DST"
for cmd_file in "$SCRIPT_DIR/commands/patent/"*.md; do
    if [[ -f "$cmd_file" ]]; then
        fname=$(basename "$cmd_file")
        cp "$cmd_file" "$COMMANDS_DST/$fname"
        echo "  [OK] Command: /patent:${fname%.md}"
    fi
done

# ── 3. Python Scripts → target/scripts/ ──────────────────
SCRIPTS_DST="$TARGET/scripts"
mkdir -p "$SCRIPTS_DST"
for py_file in "$SCRIPT_DIR/scripts/"*.py; do
    if [[ -f "$py_file" ]]; then
        fname=$(basename "$py_file")
        cp "$py_file" "$SCRIPTS_DST/$fname"
        chmod +x "$SCRIPTS_DST/$fname"
        echo "  [OK] Script: scripts/$fname"
    fi
done

# ── 4. Download USPTO SB/16 if not present ───────────────
SB16_PATH="$TARGET/patent_dossier/sb0016.pdf"
if [[ ! -f "$SB16_PATH" ]]; then
    mkdir -p "$TARGET/patent_dossier"
    echo "  [..] Downloading USPTO SB/16 form..."
    if curl -sL -o "$SB16_PATH" "https://www.uspto.gov/sites/default/files/documents/sb0016.pdf" 2>/dev/null; then
        echo "  [OK] USPTO SB/16: patent_dossier/sb0016.pdf"
    else
        echo "  [!!] Could not download SB/16. Download manually from:"
        echo "       https://www.uspto.gov/sites/default/files/documents/sb0016.pdf"
    fi
else
    echo "  [OK] USPTO SB/16: already present"
fi

# ── 5. Check Python dependencies ─────────────────────────
echo ""
if command -v python3 &>/dev/null; then
    PY_VERSION=$(python3 --version 2>&1)
    echo "  [OK] $PY_VERSION"
else
    echo "  [!!] Python3 not found. Scripts require Python 3.8+"
fi

MISSING_DEPS=""
for pkg in pypdf reportlab markdown; do
    if ! python3 -c "import $pkg" 2>/dev/null; then
        MISSING_DEPS="$MISSING_DEPS $pkg"
    fi
done

if [[ -n "$MISSING_DEPS" ]]; then
    echo "  [!!] Missing Python packages:$MISSING_DEPS"
    echo "       Run: pip install$MISSING_DEPS"
else
    echo "  [OK] All Python dependencies installed"
fi

# ── Summary ──────────────────────────────────────────────
echo ""
echo "=================================================="
echo "  INSTALLATION COMPLETE"
echo "=================================================="
echo ""
echo "QUICK START:"
echo "  cd $TARGET"
echo "  python scripts/dossier.py init"
echo "  # Then in Claude Code: /patent:start"
echo ""
echo "COMMANDS:"
echo "  /patent:start      — Begin a new patent filing"
echo "  /patent:priorart   — Prior art search + comparison matrix"
echo "  /patent:draft      — Write the provisional spec"
echo "  /patent:review     — Enablement + red team review"
echo "  /patent:contrarian — Devil's advocate viability analysis"
echo "  /patent:expand     — Idea expansion + portfolio planning"
echo "  /patent:check      — USPTO packet check + checklist"
echo "  /patent:forms      — Generate SB/16 cover sheet"
echo "  /patent:upload     — Patent Center filing guide"
echo ""
echo "SCRIPTS:"
echo "  python scripts/dossier.py status    — Session brief"
echo "  python scripts/dossier.py validate  — Pre-filing check"
echo "  python scripts/format_spec.py       — Generate spec PDF"
echo "  python scripts/fill_sb16.py         — Fill SB/16 form"
echo ""
echo "NOTE: This tool is a drafting aid, not legal advice."
echo "      Consult a registered patent attorney for legal guidance."
echo ""
