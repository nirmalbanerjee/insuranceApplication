# Troubleshooting: Script Shows Nothing

If `./start-services.sh` appears to do nothing, try these steps:

## Step 1: Verify You're Running It Correctly

Make sure you're in the project root directory:
```bash
cd /Users/nirmalbanerjee/aSimpleInsuranceApp
pwd  # Should show: /Users/nirmalbanerjee/aSimpleInsuranceApp
```

## Step 2: Check Script Permissions

```bash
ls -la start-services.sh
# Should show: -rwxr-xr-x (executable)

# If not executable, run:
chmod +x start-services.sh
```

## Step 3: Run with Explicit Bash

```bash
bash start-services.sh
```

Or:
```bash
/bin/bash start-services.sh
```

## Step 4: Check for Errors

Run with verbose output:
```bash
bash -x start-services.sh
```

This will show every command being executed.

## Step 5: Test with Simple Command First

```bash
# Test if script can even run
head -1 start-services.sh
# Should show: #!/bin/bash

# Test if you can execute it
./start-services.sh 2>&1 | head -20
```

## Step 6: Check What's Actually Happening

The script might be running but failing silently. Check:

```bash
# See if any Python processes started
ps aux | grep "python.*app.py"

# Check if ports are in use
lsof -i :5000
lsof -i :5001
lsof -i :5002
lsof -i :5003

# Check for log files
ls -la backend/*/.*.log backend/*/*.log 2>/dev/null
find backend -name "*.log" -o -name "*.pid"
```

## Step 7: Manual Test

Try starting one service manually to see what happens:

```bash
cd backend/auth-service
python3 app.py
```

If this works, you'll see Flask output. Press Ctrl+C to stop it.

## Step 8: Check Your Terminal

Some terminals don't show output immediately. Try:
- A different terminal window
- Running in Terminal.app directly (not through IDE)
- Check if output is being redirected somewhere

## Step 9: Check for Hidden Characters

The script might have encoding issues:
```bash
file start-services.sh
# Should show: Bourne-Again shell script

# Check line endings
cat -A start-services.sh | head -5
# Should not show ^M characters (Windows line endings)
```

## Step 10: Run Test Script

I've created a test script:
```bash
./test-script.sh
```

This will verify the setup and run the start script.

## Common Issues

### Issue: "Command not found"
**Solution**: Make sure you're using `./start-services.sh` (with `./`) not just `start-services.sh`

### Issue: "Permission denied"
**Solution**: 
```bash
chmod +x start-services.sh
```

### Issue: Script runs but no output
**Solution**: The script might be working but services are failing. Check log files in each service directory.

### Issue: "No such file or directory"
**Solution**: Make sure you're in the project root directory.

## Still Not Working?

If nothing works, try this minimal test:

```bash
echo "Script test" > test-output.txt
./start-services.sh
cat test-output.txt
```

If you see "Script test", the script ran. If not, there's a deeper issue with your shell or environment.

## Get Help

If you're still stuck, provide:
1. Output of: `bash -x start-services.sh 2>&1 | head -50`
2. Output of: `which bash`
3. Output of: `echo $SHELL`
4. Output of: `python3 --version`

