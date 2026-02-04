---
name: MDF Publishing
description: This skill should be used when the user asks to "publish to MDF", "submit dataset to Materials Data Facility", "publish materials dataset", "upload to Materials Data Facility", "share materials dataset", "use MDF Connect Client", or mentions "MDF publishing workflow", "Globus dataset upload", "dataset publication", or needs help with materials science data publication.
version: 0.1.0
---

# MDF Publishing

## Overview

The Materials Data Facility (MDF) provides a platform for publishing and discovering materials science datasets. This skill guides the process of publishing datasets using the MDF Connect Client Python library, which handles authentication, metadata creation, and submission through Globus infrastructure.

Publishing to MDF involves:
1. Environment setup (virtual environment, dependencies, Globus Connect)
2. Authentication with Globus Auth
3. Metadata collection (Dublin Core format)
4. Data source configuration (Globus endpoint and path)
5. Dataset submission and verification

## Prerequisites

Before beginning the publishing workflow, verify these requirements:

**Python Environment:**
- Python 3.5 or higher
- Active virtual environment (venv, poetry, or uv)
- Packages: `mdf_connect_client`, `globus-sdk`

**Globus Services:**
- Globus Auth account (Google, ORCiD, university, or free Globus ID)
- Globus Connect Personal installed and running
- Membership in "MDF Connect Convert Globus Group"

**Dataset Requirements:**
- Well-organized dataset directory
- Clear file naming conventions
- README or metadata documentation
- No sensitive files (credentials, API keys, personal data)

Use the `/mdf:setup` command to validate prerequisites automatically.

## Publishing Workflow

### 1. Verify Environment Setup

Check that the environment meets requirements:

```bash
# Verify Python version
python --version  # Should be 3.5+

# Confirm virtual environment is active
which python  # Should show .venv or poetry path

# Check required packages
pip list | grep mdf-connect-client
pip list | grep globus-sdk
```

For environment validation and automated setup, use `/mdf:setup` command.

### 2. Validate Dataset Structure

Before publishing, validate the dataset structure and contents:

**Directory Organization:**
- Logical file hierarchy
- Consistent naming conventions
- Appropriate README or metadata files
- No temporary or system files

**File Considerations:**
- Remove sensitive data (.env, credentials, API keys)
- Check file sizes are reasonable
- Verify file formats are appropriate
- Include documentation of data structure

Request dataset validation: "Can you validate my dataset structure in ./path/to/dataset?"

The dataset-validator agent checks structure, file organization, and metadata completeness.

### 3. Collect Required Metadata

MDF requires Dublin Core metadata for dataset publication:

**Required Fields:**
- **Title**: Full descriptive title of the dataset
- **Authors**: List of researcher names who created the dataset
- **Affiliations**: Institution(s) where research was conducted
- **Description**: Detailed explanation of dataset contents, methodology, and significance

**Optional Fields:**
- **Related DOIs**: Publications associated with the dataset
- **Keywords**: Tags for dataset discovery
- **Funding**: Grant information and funding sources

**Dataset Configuration:**
- **Source name**: Short identifier (lowercase, hyphens/underscores, no spaces)
- **Organization**: Typically "MDF Open" for public datasets
- **Data path**: Absolute path to dataset directory

Use `/mdf:publish` command for interactive metadata collection with prompts for each field.

### 4. Generate Publishing Script

Create a Python script that:
- Initializes MDF Connect Client with authentication
- Configures Globus endpoint and data path
- Creates Dublin Core metadata block
- Submits dataset with specified parameters

**Script Structure:**

```python
from mdf_connect_client import MDFConnectClient
from globus_sdk import LocalGlobusConnectPersonal
from pathlib import Path, PurePosixPath
import html

# Initialize Globus endpoint
local_ep = LocalGlobusConnectPersonal()
source_endpoint = local_ep.endpoint_id

# Initialize MDF client (triggers authentication)
client = MDFConnectClient()

# Create metadata
client.create_dc_block(
    title='Dataset Title',
    authors=['Author One', 'Author Two'],
    affiliations='Institution Name',
    description='Detailed dataset description',
    related_dois=['10.1234/example.doi']
)

# Set source identifier
client.set_source_name('dataset-identifier')

# Configure data path (handles Windows drives)
data_path = Path('/path/to/dataset')
if len(data_path.drive) > 0:
    globus_path = data_path.relative_to(data_path.drive + '/').as_posix()
    globus_path = PurePosixPath('/') / data_path.drive.rstrip(':') / globus_path
else:
    globus_path = data_path.absolute()

# Add data source
client.add_data_source(
    f'https://app.globus.org/file-manager?origin_id={source_endpoint}&origin_path={html.escape(str(globus_path))}'
)

# Set organization
client.set_organization("MDF Open")

# Submit dataset
result = client.submit_dataset(update=False)
print(f"Submission result: {result}")
```

The `/mdf:publish` command generates a customized script with user-provided metadata.

### 5. Review and Execute

Before running the generated script:

**Review Checklist:**
- Verify all metadata fields are accurate
- Confirm data path is correct
- Check source name follows conventions
- Ensure update flag is appropriate (False for new, True for updates)

**Execution:**
```bash
# Run the generated script
python publish_to_mdf.py
```

**Expected Behavior:**
- Browser opens for Globus authentication (first time)
- Script displays submission progress
- Success returns HTTP 202 status and source ID

**Authentication:**
- First-time users authenticate via browser
- Credentials cached for subsequent submissions
- May require re-authentication if tokens expire

### 6. Verify Submission

After successful submission:

**Confirmation Indicators:**
- HTTP status code 202 (Accepted)
- Source ID returned
- No error messages in output

**Next Steps:**
- MDF processes the submission (may take time for large datasets)
- Dataset becomes discoverable in MDF search
- Citable DOI assigned upon completion

Check submission status through MDF web interface or API.

## Using Settings for Defaults

Store frequently used metadata in `.claude/mdf-fabricator.local.md`:

```markdown
---
author:
  name: "Your Name"
  email: "your.email@institution.edu"
affiliation: "Your Institution"
organization: "MDF Open"
globus_endpoint: "endpoint-uuid-here"
---

# MDF Fabricator Settings

Personal defaults for MDF publishing workflows.
```

Settings reduce repetitive data entry while allowing overrides during workflow.

## Platform-Specific Considerations

### Windows Path Handling

Windows drive letters require special handling for Globus:

```python
# Convert C:\Users\data to Globus-compatible format
if len(data_path.drive) > 0:
    globus_path = data_path.relative_to(data_path.drive + '/').as_posix()
    globus_path = PurePosixPath('/') / data_path.drive.rstrip(':') / globus_path
else:
    globus_path = data_path.absolute()
```

Generated scripts include this logic automatically.

### Globus Connect Personal

Ensure Globus Connect Personal runs before executing publishing scripts:

**Check Status:**
- macOS/Linux: Check system tray or `ps aux | grep globusconnect`
- Windows: Check system tray icon

**Start if Needed:**
- Launch Globus Connect Personal application
- Verify endpoint appears in Globus web interface

## Common Issues and Solutions

**Authentication Failures:**
- Clear cached credentials: `rm -rf ~/.globus`
- Re-authenticate through browser
- Verify Globus account is active

**Permission Errors:**
- Confirm MDF Connect Convert Globus Group membership
- Check group membership at https://app.globus.org/groups
- Allow time for group membership to propagate

**Path Resolution Errors:**
- Verify dataset path is absolute, not relative
- Check path exists and is accessible
- Ensure Globus Connect Personal can access the directory

**Package Installation Issues:**
- Confirm virtual environment is active
- Update pip: `pip install --upgrade pip`
- Try alternative package manager: `uv pip install mdf_connect_client`

**Submission Failures:**
- Verify all required metadata fields are populated
- Check source name follows naming conventions
- Ensure organization is valid (typically "MDF Open")
- Confirm dataset path contains accessible data

For detailed troubleshooting, see `references/troubleshooting.md`.

## Additional Resources

### Reference Files

For detailed information beyond core workflow:

- **`references/mdf-api-reference.md`** - Complete MDF Connect Client API documentation
- **`references/troubleshooting.md`** - Comprehensive troubleshooting guide

### Example Files

Working examples in `examples/`:

- **`example-publishing-script.py`** - Complete, annotated publishing script

### Utility Scripts

Helper scripts in `scripts/`:

- **`check-environment.sh`** - Validate Python environment and dependencies
- **`validate-metadata.py`** - Check metadata completeness before submission

## Best Practices

**Dataset Organization:**
- Use clear, descriptive file and directory names
- Include comprehensive README documentation
- Organize files in logical hierarchy
- Remove unnecessary files before publishing

**Metadata Quality:**
- Write detailed, informative descriptions
- Include all relevant authors and affiliations
- Link to related publications via DOIs
- Use appropriate keywords for discoverability

**Version Control:**
- For dataset updates, use `update=True` flag
- Maintain consistent source names across versions
- Document changes in README or changelog
- Consider version numbers in directory structure

**Testing:**
- Validate dataset structure before publishing
- Review generated script before execution
- Test with small datasets first
- Verify submission success before cleanup

## Commands and Tools

**Available Commands:**
- `/mdf:publish` - Interactive workflow for dataset publication
- `/mdf:setup` - Validate and configure publishing environment

**Agent Support:**
- `dataset-validator` - Autonomous dataset validation

**Script Generation:**
- All workflows generate reviewable Python scripts
- Scripts are saved to current directory
- User retains control over execution

---

For complete workflow execution, use the `/mdf:publish` command which guides through metadata collection and script generation interactively.
