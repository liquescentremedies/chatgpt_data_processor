#!/bin/bash

# Make sure git-vibe.sh is executable
chmod +x git-vibe.sh

# Create aliases for this session
alias vibestart="./git-vibe.sh start"
alias vibesave="./git-vibe.sh save"
alias vibedone="./git-vibe.sh done"

echo "✅ Git vibe aliases set up for this terminal session!"
echo ""
echo "Usage:"
echo "  vibestart                                     - Start a new vibe session"
echo "  vibesave <category> \"<commit message>\"        - Save changes with category"
echo "  vibedone                                      - Complete the vibe session"
echo ""
echo "Example workflow:"
echo "  vibestart"
echo "  vibesave brainstorm \"Add AI conversation artifacts\""
echo "  vibesave explore \"Add experimental notebooks\""
echo "  vibedone"
echo ""
echo "NOTE: These aliases will only work in this terminal session."
echo "To make them permanent, add them to your ~/.bashrc or ~/.zshrc file."
