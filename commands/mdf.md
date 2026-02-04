---
description: Publish a dataset to the Materials Data Facility (MDF)
argument-hint: Optional DOI or dataset path
allowed-tools: ["Read", "Write", "Bash", "Glob", "Grep", "AskUserQuestion", "Skill", "Task", "WebFetch"]
---

# MDF Dataset Publishing

Guide the user through publishing a dataset to MDF. This command handles environment setup, metadata collection, and script generation in one flow.

**User input:** $ARGUMENTS

## Workflow

### 1. Quick Environment Check

Run these checks silently (don't show unless there's an issue):

```bash
python --version 2>/dev/null
python -c "import mdf_connect_client" 2>/dev/null
python -c "import globus_sdk" 2>/dev/null
```

**If any fail:** Inform user and offer to help fix:
- Missing packages: `pip install mdf_connect_client globus-sdk`
- No Python: Direct to python.org
- Link to MDF Connect Convert Globus Group if they haven't joined

### 2. Determine Metadata Source

**If $ARGUMENTS contains a DOI** (starts with "10."):
- Load `mdf-skill:mdf-metadata-extraction` skill
- Fetch metadata from doi.org API

**If $ARGUMENTS contains a path**:
- Check if it's a PDF → Load metadata extraction skill
- Check if it's a directory → Use as dataset path

**Otherwise**, use AskUserQuestion:
- "How would you like to provide dataset metadata?"
  - From DOI (I have a related publication)
  - From PDF (I have a research paper)
  - Manual entry

### 3. Collect Metadata

**Required fields** (pre-fill from DOI/PDF if available):
- Title
- Authors (comma-separated)
- Affiliation
- Description

**Source name**: Generate suggestion from title (lowercase, hyphens)

### 4. Configure Data Source

Use AskUserQuestion: "Where is your dataset?"
- Local directory (path on this computer)
- Remote Globus endpoint
- HTTPS URL (Zenodo, Figshare, etc.)

**For details on data sources**, load `mdf-skill:mdf-data-sources` skill.

### 5. Optional Metadata

Ask if user wants to add:
- Related DOIs
- Keywords
- Organization (default: "MDF Open")

### 6. Confirm and Generate

Show summary:
```
Dataset: [title]
Authors: [authors]
Source: [source_name]
Data: [path/url]
```

Ask: "Generate publishing script?"

**Generate** `publish_to_mdf.py` with:
- All metadata filled in
- Proper path handling (Windows drives)
- Error handling
- Clear success/failure messages

### 7. Next Steps

```
Script saved to: publish_to_mdf.py

To publish:
1. Ensure Globus Connect Personal is running (if using local data)
2. Run: python publish_to_mdf.py
3. Authenticate when browser opens (first time only)

Need help? Ask me about troubleshooting or the MDF API.
```

## Batch Mode

If user provides multiple DOI + path pairs, switch to batch mode:
- Parse all pairs
- Fetch metadata for each
- Generate single `publish_batch.py` script

## Tips

- Keep interaction conversational, not form-like
- Pre-fill as much as possible from DOI/PDF
- Validate input as you go
- Offer to save settings for future use (.claude/mdf-skill.local.md)
