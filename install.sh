#!/bin/bash
# Baby AGI Install Script
# =======================
# Installs Baby AGI intelligence layer on top of an existing Hermes Agent setup.
#
# Prerequisites:
#   - Hermes Agent installed and configured (https://hermes-agent.nousresearch.com)
#   - LLM provider configured (run `hermes setup` first)
#
# Usage:
#   curl -sSL https://raw.githubusercontent.com/yourorg/baby-agi/main/install.sh | bash
#   OR
#   git clone https://github.com/yourorg/baby-agi && cd baby-agi && ./install.sh

set -e

HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"
PLUGIN_DIR="$HERMES_HOME/plugins/baby-agi-memory"
SKILLS_DIR="$HERMES_HOME/skills/ecc"
SCRIPTS_DIR="$HERMES_HOME/scripts"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔══════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     Baby AGI — Intelligence Layer Install    ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════╝${NC}"
echo

# Check Hermes is installed
if [ ! -d "$HERMES_HOME" ]; then
    echo -e "${RED}Error: Hermes home directory not found at $HERMES_HOME${NC}"
    echo "Install Hermes first: https://hermes-agent.nousresearch.com"
    exit 1
fi

if [ ! -f "$HERMES_HOME/config.yaml" ]; then
    echo -e "${RED}Error: Hermes config.yaml not found.${NC}"
    echo "Run 'hermes setup' first to configure your LLM."
    exit 1
fi

echo -e "${GREEN}✓ Hermes detected at $HERMES_HOME${NC}"

# Determine script location (works for both curl-piped and git-clone)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ ! -f "$SCRIPT_DIR/plugins/baby-agi-memory/plugin.yaml" ]; then
    # Probably piped from curl — download
    echo -e "${YELLOW}Downloading Baby AGI...${NC}"
    SCRIPT_DIR="/tmp/baby-agi-install"
    rm -rf "$SCRIPT_DIR"
    git clone https://github.com/yourorg/baby-agi "$SCRIPT_DIR" 2>/dev/null || {
        echo -e "${RED}Could not download Baby AGI. Please git clone manually.${NC}"
        exit 1
    }
fi

# Backup existing data
BACKUP_DIR="$HERMES_HOME-backup-$(date +%Y%m%d-%H%M%S)"
echo -e "${YELLOW}Backing up existing Hermes data to $BACKUP_DIR...${NC}"
mkdir -p "$BACKUP_DIR"
[ -d "$HERMES_HOME/mnemosyne" ] && cp -r "$HERMES_HOME/mnemosyne" "$BACKUP_DIR/"
[ -d "$HERMES_HOME/memories" ] && cp -r "$HERMES_HOME/memories" "$BACKUP_DIR/"
[ -f "$HERMES_HOME/config.yaml" ] && cp "$HERMES_HOME/config.yaml" "$BACKUP_DIR/"
[ -f "$HERMES_HOME/SOUL.md" ] && cp "$HERMES_HOME/SOUL.md" "$BACKUP_DIR/"
echo -e "${GREEN}✓ Backup complete${NC}"

# Install plugin
echo -e "${YELLOW}Installing Baby AGI Memory plugin...${NC}"
mkdir -p "$PLUGIN_DIR"
cp -r "$SCRIPT_DIR/plugins/baby-agi-memory/"* "$PLUGIN_DIR/"
# Clean any pycache
rm -rf "$PLUGIN_DIR/__pycache__"
echo -e "${GREEN}✓ Plugin installed at $PLUGIN_DIR${NC}"

# Install skills
echo -e "${YELLOW}Installing skills...${NC}"
mkdir -p "$SKILLS_DIR"
for skill_dir in "$SCRIPT_DIR/skills/ecc/"*/; do
    skill_name=$(basename "$skill_dir")
    if [ -f "$skill_dir/SKILL.md" ]; then
        mkdir -p "$SKILLS_DIR/$skill_name"
        cp -r "$skill_dir/"* "$SKILLS_DIR/$skill_name/"
        echo -e "  ${GREEN}✓ $skill_name${NC}"
    fi
done

# Install consolidation script
echo -e "${YELLOW}Installing consolidation script...${NC}"
mkdir -p "$SCRIPTS_DIR"
cp "$SCRIPT_DIR/scripts/baby-agi-consolidation.sh" "$SCRIPTS_DIR/"
chmod +x "$SCRIPTS_DIR/baby-agi-consolidation.sh"
echo -e "${GREEN}✓ Consolidation script installed${NC}"

# Enable plugin in config.yaml
echo -e "${YELLOW}Enabling plugin in config.yaml...${NC}"
python3 -c "
import yaml, sys
config_path = '$HERMES_HOME/config.yaml'
try:
    with open(config_path) as f:
        config = yaml.safe_load(f) or {}
except:
    config = {}

if 'plugins' not in config:
    config['plugins'] = {}
if 'enabled' not in config['plugins']:
    config['plugins']['enabled'] = []

if 'baby-agi-memory' not in config['plugins']['enabled']:
    config['plugins']['enabled'].append('baby-agi-memory')
    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    print('Added baby-agi-memory to plugins.enabled')
else:
    print('baby-agi-memory already enabled')
" || {
    echo -e "${YELLOW}Could not auto-enable plugin. Add 'baby-agi-memory' to plugins.enabled in config.yaml manually.${NC}"
}

echo
echo -e "${BLUE}╔══════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║         Installation Complete!             ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════╝${NC}"
echo
echo -e "Next steps:"
echo -e "  1. ${GREEN}Restart Hermes${NC} — run /restart in gateway or relaunch CLI"
echo -e "  2. ${GREEN}Verify tools${NC} — baby_agi_growth, baby_agi_reflect, baby_agi_recall should appear"
echo -e "  3. ${GREEN}Import existing knowledge${NC} (optional):"
echo -e "     python3 $PLUGIN_DIR/uakf_export.py --output-dir ~/my-export"
echo -e "     # Or import from another system:"
echo -e "     python3 $PLUGIN_DIR/cross_system_import.py --source auto --input ~/other-agent-data"
echo -e "     python3 $PLUGIN_DIR/uakf_import.py --input-dir ~/agent-export"
echo -e "  4. ${GREEN}Set up nightly consolidation${NC} (optional):"
echo -e "     hermes cron create --schedule '0 3 * * *' --name 'Baby AGI Consolidation'"
echo -e "     # Or use the script: $SCRIPTS_DIR/baby-agi-consolidation.sh"
echo
echo -e "Backup saved to: $BACKUP_DIR"
echo -e "Plugin location: $PLUGIN_DIR"
echo
echo -e "${YELLOW}Baby AGI starts empty and grows with use.${NC}"
echo -e "${YELLOW}The more you use it, the smarter it gets.${NC}"