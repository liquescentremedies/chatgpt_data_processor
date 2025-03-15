#!/bin/bash

# Test script for git-vibe
# This script demonstrates how to use the git-vibe commands

echo "===== Testing git-vibe commands ====="

# Create a test directory
TEST_DIR="git-vibe-test-dir"
echo "Creating test directory: $TEST_DIR"
mkdir -p $TEST_DIR
cd $TEST_DIR

# Initialize a git repository
echo "Initializing git repository..."
git init

# Create a test file
echo "Creating test file..."
echo "# Test file for git-vibe" > README.md
git add README.md
git commit -m "Initial commit"

# Start a vibe session
echo -e "\n===== Testing 'git vibe start' ====="
git vibe start

# Make some changes
echo "Making changes..."
echo "This is a test file for git-vibe." >> README.md
echo "It demonstrates how to use git-vibe to organize work." >> README.md

# Save changes with a category
echo -e "\n===== Testing 'git vibe save' ====="
git vibe save documentation "Update README with description"

# Make more changes
echo "Making more changes..."
echo "# Additional section" >> README.md
echo "This is an additional section." >> README.md

# Save changes with a different category
echo -e "\n===== Testing 'git vibe save' with a different category ====="
git vibe save feature "Add additional section to README"

# Complete the vibe session
echo -e "\n===== Testing 'git vibe done' ====="
git vibe done

# Show git log to verify commits
echo -e "\n===== Git log to verify commits ====="
git log --oneline

# Clean up
echo -e "\n===== Cleaning up ====="
cd ..
echo "To remove the test directory, run: rm -rf $TEST_DIR"

echo -e "\n===== Test completed ====="
