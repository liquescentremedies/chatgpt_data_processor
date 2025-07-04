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

elif [ "$command" = "prompt" ]; then
    # Check if vibe session is active
    is_active=$(git config --local --get vibe.active)
    if [ "$is_active" != "true" ]; then
        echo "❌ No active vibe session. Start one with 'git vibe start'"
        exit 1
    fi
    
    # Get start commit
    start_commit=$(git config --local --get vibe.startcommit)
    if [ -z "$start_commit" ]; then
        echo "❌ Could not find start commit. Try restarting your vibe session."
        exit 1
    fi
    
    # Get repository info
    repo_name=$(basename -s .git $(git config --get remote.origin.url 2>/dev/null || echo "$(basename $(pwd))"))
    current_branch=$(git branch --show-current)
    
    # Get session info
    session_start_time=$(git show -s --format=%ci $start_commit)
    current_time=$(date "+%Y-%m-%d %H:%M:%S")
    commit_count=$(git rev-list --count $start_commit..HEAD)
    files_changed=$(git diff --name-only $start_commit..HEAD | sort -u | wc -l)
    
    # Generate prompt
    echo "# Git Vibe Session Summary for $repo_name"
    echo ""
    echo "## 1. Session Summary"
    echo ""
    echo "- **Repository:** $repo_name"
    echo "- **Branch:** $current_branch"
    echo "- **Session Start:** $session_start_time"
    echo "- **Current Time:** $current_time"
    echo "- **Commits Made:** $commit_count"
    echo "- **Files Changed:** $files_changed"
    echo ""
    
    echo "## 2. Commit Details"
    echo ""
    if [ "$commit_count" -gt 0 ]; then
        echo "### Chronological Commits:"
        echo ""
        git log --reverse --pretty=format:"- **%h** [%ad] **[%s](category: %s)**%n  %b" --date=short $start_commit..HEAD | 
        sed -E 's/\[(.*)\] (.*)\(category: (.*)\)/[\1] \2/'
        echo ""
        
        echo "### Files Changed:"
        echo ""
        git diff --name-status $start_commit..HEAD | sort | uniq |
        while read status file; do
            case $status in
                M) echo "- Modified: \`$file\`" ;;
                A) echo "- Added: \`$file\`" ;;
                D) echo "- Deleted: \`$file\`" ;;
                R*) 
                    newfile=$(echo $file | cut -f2)
                    echo "- Renamed: \`$file\` → \`$newfile\`" 
                    ;;
                *) echo "- Changed: \`$file\`" ;;
            esac
        done
        echo ""
        
        # Get most significant changes (limited to avoid huge output)
        echo "### Significant Changes:"
        echo ""
        echo "\`\`\`diff"
        git diff --stat $start_commit..HEAD | head -n 10
        echo "\`\`\`"
        echo ""
    else
        echo "No commits made in this session yet."
        echo ""
    fi
    
    echo "## 3. Technical Context"
    echo ""
    
    # Try to detect languages
    echo "### Languages and Technologies:"
    echo ""
    if command -v find >/dev/null && command -v wc >/dev/null; then
        echo "Based on file extensions in this repository:"
        find . -type f -name "*.*" | grep -v "^\./\.git/" | 
        sed 's/.*\.//' | sort | uniq -c | sort -nr | head -n 5 |
        while read count ext; do
            echo "- $ext: $count files"
        done
        echo ""
    fi
    
    # Check for package managers and dependencies
    echo "### Dependencies:"
    echo ""
    if [ -f "package.json" ]; then
        echo "Node.js project detected. Key dependencies:"
        grep -A 15 '"dependencies"' package.json | grep ":" | head -n 5 | sed 's/[",]//g' | sed 's/^[ \t]*/- /'
    elif [ -f "requirements.txt" ]; then
        echo "Python project detected. Key dependencies:"
        head -n 5 requirements.txt | sed 's/^/- /'
    elif [ -f "Gemfile" ]; then
        echo "Ruby project detected. Key dependencies:"
        grep "^gem" Gemfile | head -n 5 | sed 's/^gem /- /'
    else
        echo "No standard dependency files detected."
    fi
    echo ""
    
    echo "## 4. Questions and Goals"
    echo ""
    echo "- What specific challenges are you facing with these changes?"
    echo "- What functionality are you trying to implement or improve?"
    echo "- Are there any error messages or unexpected behaviors to address?"
    echo "- What would you like to accomplish next in this session?"
    echo ""
    
    echo "---"
    echo "Generated by Git Vibe on $(date "+%Y-%m-%d at %H:%M:%S")"
    
    echo ""
    echo "✨ AI prompt generated successfully! You can redirect this output to a file with 'git vibe prompt > prompt.md'"

else
    echo "❌ Unknown command: $command"
    echo "Available commands: start, save, done, prompt"
    exit 1
fi
