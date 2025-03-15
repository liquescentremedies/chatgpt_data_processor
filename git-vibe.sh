#!/bin/bash

# Git workflow helper for organizing work by "vibes" (focused tasks)
# Usage: git vibe <command> [arguments]

command="$1"
shift

if [ "$command" = "start" ]; then
    echo "🚀 Starting new vibe session..."
    git config --local vibe.active "true"
    git config --local vibe.startcommit "$(git rev-parse HEAD)"
    echo "Vibe session started. You can now make changes and save with 'git vibe save'"

elif [ "$command" = "save" ]; then
    if [ "$#" -lt 2 ]; then
        echo "❌ Usage: git vibe save <category> \"<message>\""
        exit 1
    fi
    
    category="$1"
    message="$2"
    
    echo "💾 Saving work in category '$category': $message"
    git add .
    git commit -m "[$category] $message"
    echo "Changes saved!"

elif [ "$command" = "done" ]; then
    echo "✅ Completing vibe session..."
    git config --local --unset vibe.active
    git config --local --unset vibe.startcommit
    echo "Vibe session completed!"

else
    echo "❌ Unknown command: $command"
    echo "Available commands: start, save, done"
    exit 1
fi
