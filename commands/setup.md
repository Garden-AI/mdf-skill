---
name: setup
description: Validate and configure the environment for MDF dataset publishing
---

# MDF Setup Command

This command validates that the user's environment is properly configured for publishing datasets to the Materials Data Facility (MDF). Check all prerequisites and offer to fix issues when possible.

## Validation Checks

Perform the following checks in order:

### 1. Python Version

Check that Python 3.5 or higher is installed:

```bash
python --version
```

**If check fails:**
- Inform user that Python 3.5+ is required
- Provide installation instructions for their platform:
  - macOS: `brew install python@3.11`
  - Linux: `sudo apt install python3.11` or equivalent
  - Windows: Download from python.org

### 2. Virtual Environment

Check if a virtual environment is active:

```bash
which python
```

The path should contain `.venv`, `venv`, or indicate a poetry/uv environment.

**If check fails:**
- Strongly recommend creating a virtual environment
- Offer to create one using `AskUserQuestion`:
  - "Which virtual environment tool would you like to use?"
  - Options: uv (recommended), poetry, venv
- If user agrees, create and activate the environment:
  - **uv**: `uv venv && source .venv/bin/activate`
  - **poetry**: `poetry init && poetry shell`
  - **venv**: `python -m venv .venv && source .venv/bin/activate`

### 3. Required Packages

Check if `mdf_connect_client` and `globus-sdk` are installed:

```bash
pip list | grep mdf-connect-client
pip list | grep globus-sdk
```

**If packages missing:**
- Offer to install them
- Use the appropriate tool for the active environment:
  - **uv**: `uv pip install mdf_connect_client globus-sdk`
  - **poetry**: `poetry add mdf-connect-client globus-sdk`
  - **pip**: `pip install mdf_connect_client globus-sdk`

### 4. Globus Connect Personal

Check if Globus Connect Personal is running:

```bash
ps aux | grep -i globusconnect
```

**If not running:**
- Inform user that Globus Connect Personal must be running
- Provide instructions:
  - macOS/Windows: Start from Applications menu
  - Linux: `globusconnectpersonal -start`
- Provide download link if not installed: https://www.globus.org/globus-connect-personal

### 5. Globus Credentials

Check if Globus authentication tokens exist:

```bash
ls ~/.globus/
```

**If no credentials:**
- Inform user they'll be prompted to authenticate on first use
- This is normal and expected
- Browser will open for Globus Auth

### 6. MDF Group Membership

**Important**: This cannot be checked programmatically.

Inform the user:
- They MUST be members of the "MDF Connect Convert Globus Group"
- Provide join link: https://app.globus.org/groups
- Search for "MDF Connect Convert" and request membership
- Membership is required before datasets can be submitted

### 7. Internet Connectivity

Test connectivity to Globus services:

```bash
curl -s --max-time 5 https://www.globus.org
```

**If check fails:**
- Inform user that internet connection is required
- Publishing requires connectivity to Globus and MDF services

## Using the Utility Script

You can use the provided environment check script for automated validation:

```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/mdf-publishing/scripts/check-environment.sh
```

This script performs all checks and provides a summary report.

## Output Format

Present results in a clear, organized format:

```
MDF Publishing Environment Setup
================================

✓ Python 3.11.5 (requirement: 3.5+)
✓ Virtual environment active: /path/to/.venv
✓ mdf_connect_client 0.4.2 installed
✓ globus-sdk 3.15.0 installed
⚠ Globus Connect Personal not running
✓ Globus credentials found
ℹ MDF Group membership required (cannot check automatically)
✓ Internet connectivity confirmed

Summary:
--------
Passed: 6/7
Warnings: 1
Action required: Start Globus Connect Personal

Next steps:
1. Start Globus Connect Personal
2. Verify MDF Connect Convert Globus Group membership
3. Run /mdf:publish to begin publishing workflow
```

## Offering Fixes

When issues are found:

1. **Use AskUserQuestion** to confirm before making changes
2. **Explain what will be done** before doing it
3. **Verify success** after each fix
4. **Provide fallback instructions** if automated fix fails

Example for missing virtual environment:

```
I notice you don't have a virtual environment active. Creating a virtual
environment is strongly recommended to avoid package conflicts.

[Ask using AskUserQuestion]
Would you like me to create a virtual environment?
- Yes, use uv (fastest)
- Yes, use poetry
- Yes, use venv (standard Python)
- No, skip this step
```

## Error Handling

If any check fails critically:

1. **Explain the issue clearly**
2. **Provide step-by-step fix instructions**
3. **Offer to help with the next step**
4. **Don't proceed with publishing until fixed**

Example:

```
✗ Python 3.4 detected (need 3.5+)

MDF publishing requires Python 3.5 or higher. Your current version (3.4)
is too old.

To fix this:
1. Install Python 3.11: brew install python@3.11 (macOS)
2. Create new venv: python3.11 -m venv .venv
3. Activate: source .venv/bin/activate
4. Run /mdf:setup again to verify

Would you like help with any of these steps?
```

## Best Practices

- **Check everything**: Don't skip any validation step
- **Be helpful**: Offer to fix issues, don't just report them
- **Explain why**: Help users understand why each requirement matters
- **Respect choices**: If user declines virtual env, document the risk but proceed
- **Test fixes**: After applying a fix, re-run the check to confirm success
- **Provide context**: Link to documentation for complex setup steps

## After Successful Setup

Once all checks pass:

```
✓ Environment is ready for MDF publishing!

You're all set to publish datasets to MDF. Next steps:

1. Organize your dataset in a directory
2. Run /mdf:publish to start the publishing workflow
3. Follow the interactive prompts to collect metadata
4. Review and run the generated publishing script

Need help? Ask me to:
- Validate your dataset structure
- Review metadata before publishing
- Troubleshoot any issues

Ready to publish? Run: /mdf:publish
```

---

**Important**: This command should be run before attempting to publish a dataset. It ensures all prerequisites are met and helps prevent common errors during the publishing workflow.
