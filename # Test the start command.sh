# Test the start command
~/git-vibe.sh start

# Verify it set the config values
git config --local vibe.active
git config --local vibe.startcommit

# Create some changes
echo "Some changes" > test.txt

# Test the save command
~/git-vibe.sh save feature "Add test file"

# Verify the commit was created with correct message
git log -1 --pretty=format:"%s"

# Make more changes
echo "More changes" >> test.txt

# Save another change
~/git-vibe.sh save refactor "Update test file"

# Test the done command
~/git-vibe.sh done

# Verify config values were unset
git config --local vibe.active || echo "Config value removed"
git config --local vibe.startcommit || echo "Config value removed"