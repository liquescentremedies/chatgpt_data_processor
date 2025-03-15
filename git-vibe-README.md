# Git Vibe

A Git workflow helper for organizing work by "vibes" (focused tasks).

## Installation

The script has been set up with the following steps:

1. The `git-vibe.sh` script has been copied to your home directory (`~/git-vibe.sh`)
2. The script has been made executable with `chmod +x ~/git-vibe.sh`
3. A Git alias has been set up to allow you to use `git vibe` commands:
   ```
   git config --global alias.vibe '!~/git-vibe.sh'
   ```

## Usage

Git Vibe provides four main commands:

### 1. Start a Vibe Session

```bash
git vibe start
```

This command:
- Marks the beginning of a focused work session
- Sets local Git config variables to track the session
- Records the current commit as the starting point

### 2. Save Work with Categories

```bash
git vibe save <category> "<message>"
```

This command:
- Stages all changes (`git add .`)
- Creates a commit with a categorized message: `[<category>] <message>`
- Examples of categories: feature, bugfix, refactor, docs, test, etc.

Example usage:
```bash
git vibe save feature "Add user authentication"
git vibe save bugfix "Fix login redirect issue"
git vibe save docs "Update API documentation"
```

### 3. Complete a Vibe Session

```bash
git vibe done
```

This command:
- Marks the end of a focused work session
- Cleans up the local Git config variables

### 4. Prompt the AI Agent

```bash
git vibe prompt
```

This command generates a comprehensive prompt for AI assistants with the following structured sections:

1. **Session Summary**
   - Overview of the current vibe session
   - Start time, duration, and focus area
   - Number of commits and files changed

2. **Commit Details**
   - Chronological list of commits with categories
   - File changes per commit
   - Code snippets of significant changes

3. **Technical Context**
   - Languages and frameworks used
   - Dependencies and environment information
   - Project structure relevant to changes

4. **Questions and Goals**
   - Specific questions about the implementation
   - Goals for the current development session
   - Areas where assistance is needed

Example usage:
```bash
# After making several commits in a vibe session
git vibe prompt > ai-prompt.md

# Review and edit the prompt if needed
nano ai-prompt.md

# Share with your AI assistant
```

The structured format helps AI assistants understand your work context and provide more relevant assistance.

## Testing

A test script has been created to demonstrate how Git Vibe works:

```bash
./git-vibe-test.sh
```

This script:
1. Creates a test Git repository
2. Demonstrates the full workflow:
   - Starting a vibe session
   - Making changes and saving them with categories
   - Completing the vibe session
3. Shows the Git log to verify the commits

After running the test, you can remove the test directory with:
```bash
rm -rf git-vibe-test-dir
```

## Manual Testing

To test the script manually in an existing repository:

1. Navigate to a Git repository
2. Start a vibe session:
   ```bash
   git vibe start
   ```
3. Make some changes to files
4. Save your changes with a category:
   ```bash
   git vibe save feature "Add new functionality"
   ```
5. Make more changes if desired and save them with different categories
6. Complete the vibe session:
   ```bash
   git vibe done
   ```
7. Check your Git history to see the categorized commits:
   ```bash
   git log --oneline
