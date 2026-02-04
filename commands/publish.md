---
name: publish
description: Interactive workflow to publish a materials science dataset to MDF
---

# MDF Publish Command

This command guides the user through an interactive workflow to collect dataset metadata and generate a Python publishing script for MDF submission. The workflow ensures all required information is gathered and produces a reviewable script that the user can execute at their discretion.

## Workflow Overview

1. Check prerequisites (optionally run quick environment check)
2. Load user defaults from settings (if available)
3. Collect required metadata interactively
4. Collect optional metadata
5. Generate Python publishing script
6. Save script to file
7. Provide execution instructions

## Step 1: Prerequisites Check

Before starting the metadata collection workflow, perform a quick check:

```bash
# Check if virtual environment is active
which python

# Check if required packages are installed
python -c "import mdf_connect_client" 2>/dev/null
python -c "import globus_sdk" 2>/dev/null
```

**If checks fail:**
- Inform the user: "Your environment may not be fully configured."
- Recommend: "Run `/mdf:setup` to validate and configure your environment."
- Ask using `AskUserQuestion`: "Would you like me to run setup checks first?"
  - If yes, run the setup validation
  - If no, proceed but warn that submission may fail

## Step 2: Load User Settings

Check for user settings in `.claude/mdf-fabricator.local.md`:

```bash
test -f .claude/mdf-fabricator.local.md
```

**If settings file exists:**
- Read the file to extract default values from YAML frontmatter
- Look for fields: `author.name`, `author.email`, `affiliation`, `organization`, `globus_endpoint`
- Use these as default values in the workflow (but allow overrides)
- Inform user: "Using your saved settings from .claude/mdf-fabricator.local.md"

**If no settings file:**
- Proceed with empty defaults
- At the end, offer to save settings for future use

## Step 3: Collect Required Metadata

Use `AskUserQuestion` tool to collect required metadata interactively. Present questions one at a time or in logical groups.

### Dataset Title

**Question**: "What is the title of your dataset?"

**Guidance to provide**:
- Use a descriptive, informative title
- Include key aspects: material type, measurement type, conditions
- Example: "High-Temperature XRD Data for NMC Battery Cathodes"

**Validation**:
- Must not be empty
- Should be at least 10 characters
- Warn if too short or too vague

### Authors

**Question**: "Who are the authors of this dataset? (Provide full names, comma-separated)"

**Guidance to provide**:
- List all researchers who contributed to the dataset
- Use full names (First Last format)
- Comma-separated for multiple authors
- Example: "Jane Doe, John Smith, Alice Johnson"

**Processing**:
- Split by comma
- Strip whitespace from each name
- Create list: `['Jane Doe', 'John Smith', 'Alice Johnson']`

**Validation**:
- Must have at least one author
- Warn if names are very short (< 3 characters)

### Affiliations

**Question**: "What is the institutional affiliation for this research?"

**Guidance to provide**:
- Provide the full name of the institution(s)
- Include department/lab if relevant
- Example: "Materials Science Department, National Laboratory"
- For multiple institutions, list all: "University A, National Lab B"

**Validation**:
- Must not be empty
- Should be reasonably descriptive (> 5 characters)

### Description

**Question**: "Provide a detailed description of your dataset:"

**Guidance to provide**:
- Describe what the dataset contains
- Explain the methodology used
- Note any important conditions or parameters
- Mention the intended use cases
- Aim for 3-5 sentences minimum

**Validation**:
- Must not be empty
- Should be at least 50 characters
- Warn if very short (< 100 characters)
- Suggest including: contents, methodology, formats, intended use

### Source Name

**Question**: "Choose a unique identifier for this dataset (source name):"

**Guidance to provide**:
- Lowercase letters only
- Numbers, hyphens, underscores allowed
- No spaces or special characters
- Should be descriptive and unique
- Example: "nmc-battery-xrd-2024" or "organic_pv_dataset_v1"

**Validation**:
- Must match pattern: `^[a-z0-9_-]+$`
- Warn if too short (< 5 characters)
- Warn if too long (> 100 characters)
- Reject if contains invalid characters

### Dataset Path

**Question**: "What is the absolute path to your dataset directory?"

**Guidance to provide**:
- Must be an absolute path (not relative)
- Directory should contain your dataset files
- Example: "/Users/researcher/datasets/my-dataset"
- Or: "C:/Users/researcher/datasets/my-dataset" (Windows)

**Validation**:
- Check that path exists using `ls` or `test -d`
- Must be absolute (starts with / or drive letter)
- Warn if path doesn't exist
- Offer to help locate the correct path

## Step 4: Collect Optional Metadata

Ask user if they want to provide optional metadata:

**Use AskUserQuestion**: "Would you like to add optional metadata? (recommended)"
- Yes, add all optional fields
- Yes, add some optional fields
- No, skip optional metadata

### Related DOIs (Optional)

**Question**: "Do you have related publications? (Provide DOIs, comma-separated)"

**Guidance to provide**:
- Provide just the DOI identifier, not the full URL
- Correct: "10.1016/j.jpowsour.2023.123456"
- Incorrect: "https://doi.org/10.1016/j.jpowsour.2023.123456"
- Leave empty if no related publications

**Processing**:
- Split by comma
- Strip whitespace
- Validate DOI format (starts with "10.")

### Keywords (Optional)

**Question**: "Provide keywords for dataset discovery (comma-separated):"

**Guidance to provide**:
- Use terms that describe the dataset
- Include material types, measurement techniques, properties
- Example: "battery, lithium-ion, XRD, cathode, NMC"

**Processing**:
- Split by comma
- Strip whitespace
- Create list of keywords

### Organization

**Question**: "Which organization should this dataset be published under?"

**Default**: "MDF Open" (pre-selected)

**Guidance**:
- "MDF Open" is standard for public, open datasets
- Use a different organization only if you have a specific agreement with MDF

## Step 5: Confirm Metadata

Before generating the script, display a summary of all collected metadata:

```
Dataset Metadata Summary
========================

Title: [title]
Authors: [author1, author2, ...]
Affiliations: [affiliations]
Description: [first 100 chars...]
Source Name: [source-name]
Dataset Path: [path]
Organization: [organization]
Related DOIs: [dois] (if provided)
Keywords: [keywords] (if provided)
```

**Use AskUserQuestion**: "Is this information correct?"
- Yes, generate publishing script
- No, let me modify some fields (ask which ones to change)

## Step 6: Generate Publishing Script

Create a Python script with all metadata filled in. Use the template from `skills/mdf-publishing/examples/example-publishing-script.py` as a base.

**Script structure**:
1. Imports
2. Globus endpoint initialization
3. MDF client initialization
4. Metadata block creation (with user's values)
5. Source name configuration
6. Data path handling (including Windows drive conversion)
7. Data source URL creation
8. Organization setting
9. Dataset submission
10. Error handling
11. Success confirmation

**Important Windows path handling**:
```python
data_path = Path('[user_provided_path]')

# Convert Windows paths to Globus format
if len(data_path.drive) > 0:
    globus_path = data_path.relative_to(data_path.drive + '/').as_posix()
    globus_path = PurePosixPath('/') / data_path.drive.rstrip(':') / globus_path
else:
    globus_path = data_path.absolute()
```

## Step 7: Save Script to File

Save the generated script to the current directory:

**Filename**: `publish_to_mdf.py`

**If file already exists**:
- Use `AskUserQuestion`: "File publish_to_mdf.py already exists. Overwrite?"
  - Yes, overwrite (default)
  - No, save as different name (ask for name)

**After saving**:
- Confirm: "✓ Publishing script saved to: publish_to_mdf.py"
- Make script executable: `chmod +x publish_to_mdf.py`

## Step 8: Provide Execution Instructions

After successfully generating and saving the script:

```
✓ Publishing script generated successfully!

The script has been saved to: publish_to_mdf.py

What happens next:
------------------

1. Review the script to verify all metadata is correct:
   cat publish_to_mdf.py

2. Ensure Globus Connect Personal is running:
   - macOS/Windows: Check system tray icon
   - Linux: ps aux | grep globusconnect

3. Run the publishing script:
   python publish_to_mdf.py

4. Authenticate with Globus (browser will open on first run)

5. Confirm successful submission:
   - Look for HTTP 202 status code
   - Note the returned source ID

The script includes:
- Full error handling and troubleshooting guidance
- Automatic Windows path conversion
- Clear success/failure messages

Need help?
----------
- Validate dataset first: "Can you validate my dataset structure?"
- Environment issues: Run /mdf:setup
- Questions: Just ask!

When you're ready, run: python publish_to_mdf.py
```

## Step 9: Offer to Save Settings (Optional)

If no settings file exists, offer to save user's information for future use:

**Use AskUserQuestion**: "Would you like to save these settings for future publishing?"
- Yes, save for this project (.claude/mdf-fabricator.local.md)
- No, don't save

**If yes, create settings file**:

```markdown
---
author:
  name: "[author_name]"
  email: "[author_email if collected]"
affiliation: "[affiliation]"
organization: "[organization]"
globus_endpoint: "[endpoint_id if can be determined]"
---

# MDF Fabricator Settings

Your personal defaults for MDF dataset publishing.
These values will be used as defaults in future workflows.
```

## Error Handling

### Environment Not Ready

If prerequisites fail:
```
✗ Environment check failed

Your environment is not properly configured for MDF publishing.

Please run: /mdf:setup

This will validate and help configure:
- Python version
- Virtual environment
- Required packages
- Globus Connect Personal
```

### Invalid Input

If user provides invalid input:
- Explain why it's invalid
- Provide the correct format
- Ask again with better guidance
- Offer examples

### Path Doesn't Exist

If dataset path is not found:
```
✗ Dataset path not found: [path]

The specified directory doesn't exist. Please check:
1. Is the path correct?
2. Do you have permission to access it?
3. Is it an absolute path (not relative)?

Would you like to:
- Provide a different path
- Browse to locate the directory
- Cancel and organize dataset first
```

## Best Practices

- **Be conversational**: This is an interactive workflow, not a form
- **Provide context**: Explain why each field is needed
- **Give examples**: Show what good input looks like
- **Validate early**: Check input as you collect it, not at the end
- **Allow corrections**: Let users fix mistakes without restarting
- **Save time**: Use settings to pre-fill repeated information
- **Review before action**: Always confirm before generating the script
- **Guide next steps**: Don't just generate and abandon - explain what to do next

## Tips for Better Metadata

Share these tips during the workflow:

**For Titles**:
- "Include the material system, measurement type, and key conditions"
- "Example: 'Cyclic Voltammetry Data for Lithium-Iron-Phosphate at Elevated Temperatures'"

**For Descriptions**:
- "Describe what someone would find if they downloaded your dataset"
- "Include: contents, methodology, file formats, intended applications"
- "3-5 sentences is a good target"

**For Source Names**:
- "Use a pattern: [material]-[measurement]-[year]"
- "Example: nmc-xrd-2024 or lipf6-raman-v2"
- "Keep it short but descriptive"

## Example Full Workflow

```
User: /mdf:publish