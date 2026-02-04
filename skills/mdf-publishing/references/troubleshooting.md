# MDF Publishing Troubleshooting Guide

Comprehensive solutions for common issues when publishing to MDF.

## Authentication Issues

### Browser Window Doesn't Open

**Problem:** MDFConnectClient() doesn't open authentication browser.

**Solutions:**
```bash
# Check if authentication tokens already exist
ls -la ~/.globus/

# If tokens exist but auth still fails, clear them
rm -rf ~/.globus/

# Run script again to trigger fresh authentication
python publish_to_mdf.py
```

**For headless servers:**
```python
# Use manual authentication
from mdf_connect_client import MDFConnectClient

client = MDFConnectClient(no_browser=True)
# Follow the URL printed to console
# Paste authorization code when prompted
```

### Authentication Token Expired

**Problem:** "Token has expired" or "Invalid token" errors.

**Solutions:**
```bash
# Clear cached tokens
rm -rf ~/.globus/

# Re-authenticate
python publish_to_mdf.py
```

### Permission Denied

**Problem:** "Permission denied" or "Not authorized" errors.

**Cause:** Not a member of MDF Connect Convert Globus Group.

**Solution:**
1. Visit https://app.globus.org/groups
2. Search for "MDF Connect Convert"
3. Join the group
4. Wait 5-10 minutes for membership to propagate
5. Retry submission

**Verify membership:**
```python
from globus_sdk import AuthClient, AccessTokenAuthorizer

auth_client = AuthClient()
token = auth_client.oauth2_get_authorize_url()
# Check groups in web interface
```

## Globus Connect Personal Issues

### Endpoint Not Found

**Problem:** "Endpoint not found" or "Cannot locate endpoint" errors.

**Check if GCP is running:**
```bash
# macOS/Linux
ps aux | grep globusconnectpersonal

# Or check Globus web interface
# https://app.globus.org/file-manager
```

**Solutions:**

1. **Start Globus Connect Personal:**
   - macOS: Open Globus Connect Personal from Applications
   - Windows: Start from Start Menu
   - Linux: `globusconnectpersonal -start`

2. **Verify endpoint is activated:**
   ```python
   from globus_sdk import LocalGlobusConnectPersonal

   try:
       local_ep = LocalGlobusConnectPersonal()
       print(f"Endpoint ID: {local_ep.endpoint_id}")
   except Exception as e:
       print(f"Error: {e}")
       print("Ensure Globus Connect Personal is running")
   ```

3. **Restart Globus Connect Personal:**
   - Close the application completely
   - Restart
   - Wait 30 seconds for endpoint to register

### Path Not Accessible

**Problem:** "Permission denied" or "Path not accessible" errors.

**Cause:** Globus Connect Personal cannot access the specified path.

**Solutions:**

1. **Check GCP configuration:**
   - Open Globus Connect Personal settings
   - Verify "Accessible Folders" includes your dataset path
   - Add path if missing

2. **Verify path exists:**
   ```bash
   ls -la /path/to/dataset
   ```

3. **Check path permissions:**
   ```bash
   # Ensure directory is readable
   chmod -R 755 /path/to/dataset
   ```

4. **Use absolute paths:**
   ```python
   from pathlib import Path

   # Convert relative to absolute
   data_path = Path('./my-dataset').resolve()
   print(f"Absolute path: {data_path}")
   ```

## Package Installation Issues

### Cannot Install mdf_connect_client

**Problem:** `pip install mdf_connect_client` fails.

**Solutions:**

1. **Ensure virtual environment is active:**
   ```bash
   # Check Python location
   which python
   # Should show .venv/bin/python or similar

   # If not in venv, create and activate
   python -m venv .venv
   source .venv/bin/activate  # macOS/Linux
   .venv\Scripts\activate     # Windows
   ```

2. **Update pip:**
   ```bash
   pip install --upgrade pip setuptools wheel
   pip install mdf_connect_client
   ```

3. **Use alternative installer:**
   ```bash
   # Try with uv (faster)
   uv pip install mdf_connect_client

   # Or with poetry
   poetry add mdf-connect-client
   ```

4. **Check for conflicts:**
   ```bash
   # Create fresh environment
   rm -rf .venv
   python -m venv .venv
   source .venv/bin/activate
   pip install mdf_connect_client globus-sdk
   ```

### Module Not Found After Installation

**Problem:** `ModuleNotFoundError: No module named 'mdf_connect_client'`

**Solutions:**

1. **Verify installation:**
   ```bash
   pip list | grep mdf-connect-client
   ```

2. **Check Python interpreter:**
   ```bash
   # Ensure running with venv Python
   which python
   python --version

   # Explicitly use venv Python
   .venv/bin/python publish_to_mdf.py
   ```

3. **Reinstall in current environment:**
   ```bash
   pip uninstall mdf_connect_client
   pip install mdf_connect_client
   ```

## Metadata Validation Errors

### Missing Required Fields

**Problem:** "Required field missing" errors.

**Solution:**
```python
# Ensure all required fields are provided
client.create_dc_block(
    title='...',        # Required
    authors=[...],      # Required - must be non-empty list
    affiliations='...', # Required
    description='...'   # Required - meaningful description
)

client.set_source_name('...')  # Required
client.add_data_source('...')  # Required
client.set_organization('...')  # Required
```

### Invalid Source Name

**Problem:** "Invalid source name" or "Source name already exists" errors.

**Source name requirements:**
- Lowercase letters only
- Numbers allowed
- Hyphens and underscores allowed
- No spaces or special characters
- Must be unique among your submissions

**Examples:**
```python
# Valid
client.set_source_name('battery-data-2024')
client.set_source_name('nmc_cycling_v2')
client.set_source_name('dataset-123')

# Invalid
client.set_source_name('Battery Data')      # Spaces
client.set_source_name('Data_Set_V1.0')    # Period
client.set_source_name('DATASET-2024')     # Uppercase
```

**For updates:**
```python
# Use same source name with update=True
client.set_source_name('battery-data-2024')
result = client.submit_dataset(update=True)
```

### Empty Author List

**Problem:** "Authors list cannot be empty" error.

**Solution:**
```python
# Must provide at least one author
client.create_dc_block(
    title='Dataset Title',
    authors=['John Doe'],  # At least one
    affiliations='Institution',
    description='Description'
)
```

## Path Handling Issues

### Windows Drive Letter Problems

**Problem:** Path with Windows drive (C:\) not working.

**Solution:**
```python
from pathlib import Path, PurePosixPath

data_path = Path('C:/Users/researcher/data')

# Convert Windows path to Globus format
if len(data_path.drive) > 0:
    globus_path = data_path.relative_to(data_path.drive + '/').as_posix()
    globus_path = PurePosixPath('/') / data_path.drive.rstrip(':') / globus_path
else:
    globus_path = data_path.absolute()

# Result: /C/Users/researcher/data (Globus format)
```

**Test conversion:**
```python
print(f"Original: {data_path}")
print(f"Globus: {globus_path}")
```

### Spaces in Paths

**Problem:** Paths with spaces cause errors.

**Solution:**
```python
import html
from pathlib import Path

# Properly escape path for URL
data_path = Path('/Users/researcher/My Documents/dataset')
escaped = html.escape(str(data_path))

url = f'https://app.globus.org/file-manager?origin_id={endpoint}&origin_path={escaped}'
```

### Relative vs Absolute Paths

**Problem:** Relative paths don't resolve correctly.

**Solution:**
```python
from pathlib import Path

# Convert relative to absolute
relative = Path('./my-dataset')
absolute = relative.resolve()

print(f"Relative: {relative}")
print(f"Absolute: {absolute}")

# Use absolute for submission
client.add_data_source(f'...&origin_path={absolute}')
```

## Submission Failures

### HTTP 400 Bad Request

**Problem:** "400 Bad Request" response from server.

**Possible causes and solutions:**

1. **Invalid metadata:**
   ```python
   # Check all required fields are set
   # Verify no empty strings or None values
   ```

2. **Malformed DOI:**
   ```python
   # DOIs should be just the identifier
   related_dois=['10.1234/example']  # Correct
   related_dois=['https://doi.org/10.1234/example']  # Incorrect
   ```

3. **Invalid organization:**
   ```python
   # Use exactly: "MDF Open"
   client.set_organization("MDF Open")
   ```

### HTTP 409 Conflict

**Problem:** "409 Conflict" - dataset already exists.

**Solutions:**

1. **Update existing dataset:**
   ```python
   result = client.submit_dataset(update=True)
   ```

2. **Use different source name:**
   ```python
   client.set_source_name('dataset-v2')  # Different name
   result = client.submit_dataset(update=False)
   ```

### HTTP 500 Server Error

**Problem:** "500 Internal Server Error" from MDF.

**Solutions:**

1. **Retry after delay:**
   ```python
   import time

   for attempt in range(3):
       try:
           result = client.submit_dataset()
           break
       except Exception as e:
           if '500' in str(e) and attempt < 2:
               print(f"Server error, retrying in 60s...")
               time.sleep(60)
           else:
               raise
   ```

2. **Check MDF status:**
   - Visit https://materialsdatafacility.org/
   - Check for service announcements
   - Contact MDF support if persistent

### Timeout Errors

**Problem:** Submission times out for large datasets.

**Solutions:**

1. **Increase timeout:**
   ```python
   import socket
   socket.setdefaulttimeout(300)  # 5 minutes

   result = client.submit_dataset()
   ```

2. **Split large datasets:**
   - Divide into smaller logical units
   - Submit separately
   - Link via related_dois

3. **Use Globus Transfer directly:**
   - For very large datasets (>100GB)
   - Contact MDF for guidance

## Dataset Validation Issues

### Sensitive Files Detected

**Problem:** Dataset contains credentials or API keys.

**Solution:**
```bash
# Find and remove sensitive files
fd -H -I '\.env' ./dataset
fd -H -I 'credentials' ./dataset
fd -H -I 'secrets' ./dataset

# Remove before publishing
rm ./dataset/.env
rm ./dataset/credentials.json
```

**Create .gitignore:**
```bash
cat > ./dataset/.gitignore << EOF
.env
*.key
credentials.json
secrets/
EOF
```

### Large File Warnings

**Problem:** Files larger than 1GB cause slow uploads.

**Solutions:**

1. **Compress large files:**
   ```bash
   gzip large-file.dat
   tar -czf archive.tar.gz large-directory/
   ```

2. **Split large files:**
   ```bash
   split -b 500M large-file.dat part-
   ```

3. **Use appropriate formats:**
   - HDF5 for numerical data
   - Parquet for tabular data
   - Compressed archives for text

### Missing Metadata Files

**Problem:** No README or documentation.

**Solution:**
```bash
# Create README
cat > ./dataset/README.md << EOF
# Dataset Title

## Description
Brief description of dataset contents.

## File Structure
- \`data/\` - Raw data files
- \`processed/\` - Processed data
- \`metadata.json\` - Metadata

## Data Format
Description of file formats and fields.

## Citation
How to cite this dataset.
EOF
```

## Performance Issues

### Slow Script Execution

**Problem:** Publishing script runs very slowly.

**Causes and solutions:**

1. **Large dataset transfer:**
   - Normal for datasets >10GB
   - Globus handles in background
   - Script completes before transfer finishes

2. **Network connectivity:**
   ```bash
   # Test Globus connectivity
   ping transfer.api.globus.org
   ```

3. **Globus Connect Personal:**
   - Check CPU/memory usage
   - Restart if consuming excessive resources

### Browser Stuck on Auth Page

**Problem:** Authentication page doesn't proceed.

**Solutions:**

1. **Try different browser:**
   - Chrome, Firefox, Safari
   - Ensure JavaScript enabled
   - Disable browser extensions temporarily

2. **Clear browser cache:**
   - Clear cookies for globus.org
   - Try private/incognito window

3. **Manual token flow:**
   ```python
   client = MDFConnectClient(no_browser=True)
   # Copy URL from console
   # Authenticate manually
   # Paste code back
   ```

## Environment Issues

### Python Version Too Old

**Problem:** "Python 3.5+ required" error.

**Solution:**
```bash
# Check version
python --version

# Install newer Python
# macOS
brew install python@3.11

# Linux
sudo apt install python3.11

# Use specific version
python3.11 -m venv .venv
source .venv/bin/activate
pip install mdf_connect_client
```

### Virtual Environment Not Activated

**Problem:** Packages installed but not found.

**Solution:**
```bash
# Check if venv active
which python
# Should show .venv/bin/python

# Activate if needed
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows

# Verify
which python
pip list
```

### Conflicting Dependencies

**Problem:** Package version conflicts.

**Solution:**
```bash
# Create isolated environment
rm -rf .venv
python -m venv .venv
source .venv/bin/activate

# Install in order
pip install --upgrade pip
pip install globus-sdk
pip install mdf_connect_client

# Verify
pip check
```

## Getting Help

### Debugging Steps

1. **Enable verbose output:**
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)

   from mdf_connect_client import MDFConnectClient
   client = MDFConnectClient()
   ```

2. **Capture full error:**
   ```python
   import traceback

   try:
       result = client.submit_dataset()
   except Exception as e:
       traceback.print_exc()
       print(f"Error details: {e}")
   ```

3. **Check versions:**
   ```python
   import mdf_connect_client
   import globus_sdk
   import sys

   print(f"Python: {sys.version}")
   print(f"MDF Client: {mdf_connect_client.__version__}")
   print(f"Globus SDK: {globus_sdk.__version__}")
   ```

### Contact Support

**MDF Support:**
- Email: support@materialsdatafacility.org
- Include: error messages, Python version, MDF client version
- Describe: dataset size, submission attempts, error timing

**Globus Support:**
- Help: https://docs.globus.org/how-to/
- For Globus Connect Personal issues
- For endpoint/transfer problems

**Community Resources:**
- MDF GitHub: https://github.com/materials-data-facility
- Stack Overflow: Tag `materials-data-facility`
- Globus Forums: https://www.globusworld.org/community

## Quick Diagnostic Script

Run this to diagnose common issues:

```python
#!/usr/bin/env python3
"""MDF Publishing Diagnostic Script"""

import sys
import subprocess
from pathlib import Path

def check_python_version():
    version = sys.version_info
    if version >= (3, 5):
        print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor} (need 3.5+)")
        return False

def check_venv():
    if sys.prefix != sys.base_prefix:
        print(f"✓ Virtual environment active: {sys.prefix}")
        return True
    else:
        print("✗ No virtual environment active")
        return False

def check_packages():
    try:
        import mdf_connect_client
        print(f"✓ mdf_connect_client {mdf_connect_client.__version__}")
        mdf_ok = True
    except ImportError:
        print("✗ mdf_connect_client not installed")
        mdf_ok = False

    try:
        import globus_sdk
        print(f"✓ globus_sdk {globus_sdk.__version__}")
        globus_ok = True
    except ImportError:
        print("✗ globus_sdk not installed")
        globus_ok = False

    return mdf_ok and globus_ok

def check_globus_connect():
    result = subprocess.run(
        ['ps', 'aux'],
        capture_output=True,
        text=True
    )
    if 'globusconnect' in result.stdout.lower():
        print("✓ Globus Connect Personal is running")
        return True
    else:
        print("✗ Globus Connect Personal not running")
        return False

def check_credentials():
    globus_dir = Path.home() / '.globus'
    if globus_dir.exists():
        print(f"✓ Globus credentials directory exists")
        return True
    else:
        print("✗ No Globus credentials found")
        return False

if __name__ == '__main__':
    print("MDF Publishing Environment Diagnostic\n")

    checks = [
        check_python_version(),
        check_venv(),
        check_packages(),
        check_globus_connect(),
        check_credentials()
    ]

    print(f"\nPassed: {sum(checks)}/{len(checks)}")

    if all(checks):
        print("\n✓ Environment ready for MDF publishing")
    else:
        print("\n✗ Please fix issues above before publishing")
```

Save as `diagnose_mdf.py` and run:
```bash
python diagnose_mdf.py
```
