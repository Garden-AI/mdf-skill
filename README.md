# MDF Skill

Claude Code plugin for publishing materials science datasets to the Materials Data Facility (MDF).

## Overview

MDF Skill simplifies the process of publishing materials science datasets to the Materials Data Facility by providing:

- **Automatic metadata extraction** from PDFs and DOIs via doi.org API
- Interactive workflow for collecting dataset metadata
- Automatic environment validation (virtual environment, dependencies, Globus Connect)
- Dataset structure validation before publishing
- Python script generation for MDF submission
- Support for both local and remote data sources (not just Globus Connect Personal)
- Configurable user defaults to streamline repeat publishing

## Features

### Commands

- `/mdf:publish` - Interactive workflow to collect metadata and generate a publishing script
- `/mdf:setup` - Verify and configure your environment for MDF publishing

### Skills

- **MDF Publishing** - Autonomous help and guidance when working with MDF datasets

### Agents

- **dataset-validator** - Validates dataset structure, files, and metadata before publishing

### Settings

Store your default metadata in `.claude/mdf-skill.local.md` to speed up repeat publishing:

```markdown
---
author:
  name: "Your Name"
  email: "your.email@example.com"
affiliation: "Your Institution"
organization: "MDF Open"
globus_endpoint: "your-endpoint-id"
---

# MDF Skill Settings

Your personal defaults for MDF dataset publishing.
```

## Prerequisites

Before using this plugin, ensure you have:

1. **Python 3.5 or higher**
2. **Globus Auth account** (Google, ORCiD, university, or free Globus ID)
3. **MDF Connect Convert Globus Group membership** - Join at https://app.globus.org/groups
4. **Globus Connect Personal installed and running** - For uploading local datasets

## Installation

### From Local Directory

```bash
cc --plugin-dir /Users/hayden/code/mdf-skill
```

### For Development

```bash
git clone <repository-url>
cd mdf-skill
cc --plugin-dir .
```

## Quick Start

1. **Set up your environment:**
   ```
   /mdf:setup
   ```
   This will check your Python environment, virtual environment, and dependencies.

2. **Publish a dataset:**
   ```
   /mdf:publish
   ```
   Follow the interactive prompts to collect metadata, then review and run the generated script.

3. **Validate before publishing:**
   Ask Claude to validate your dataset:
   ```
   Can you validate my dataset in ./my-dataset/?
   ```

## Usage

### Publishing Workflow

1. Organize your dataset in a directory with clear structure
2. Run `/mdf:publish` to start the interactive workflow
3. Answer questions about your dataset (title, authors, description, etc.)
4. Review the generated `publish_to_mdf.py` script
5. Run the script: `python publish_to_mdf.py`
6. Authenticate with Globus when prompted
7. Confirm successful submission (HTTP 202 response)

### Environment Setup

The `/mdf:setup` command checks:
- Python version (3.5+)
- Active virtual environment (venv, poetry, uv)
- Required packages (`mdf_connect_client`, `globus-sdk`)
- Globus Connect Personal status

It offers to fix issues like:
- Creating a virtual environment
- Installing missing packages
- Providing guidance for Globus Connect setup

### Dataset Validation

The dataset-validator agent automatically activates when you're about to publish, or you can request validation explicitly:

```
Can you validate my dataset structure before I publish to MDF?
```

It checks for:
- Dataset directory accessibility
- File naming conventions
- Presence of README/metadata files
- No sensitive files (.env, credentials, etc.)
- Reasonable file sizes and counts
- Metadata completeness

## Configuration

### User Defaults

Create `.claude/mdf-skill.local.md` to store your default metadata:

```markdown
---
author:
  name: "Jane Researcher"
  email: "jane@university.edu"
affiliation: "University Research Lab"
organization: "MDF Open"
globus_endpoint: "abc123-endpoint-id"
---

# MDF Skill Settings

These defaults will be used for all MDF publishing workflows.
You'll still be prompted to confirm or override them.
```

All fields are optional. Missing values will be prompted during the workflow.

## Examples

See `skills/mdf-publishing/examples/` for:
- Sample dataset structures
- Example publishing scripts
- Common metadata patterns

## Troubleshooting

**Globus authentication issues:**
- Clear cached credentials: `rm -rf ~/.globus`
- Re-authenticate through MDF Connect Client

**Package installation errors:**
- Ensure you're in an active virtual environment
- Try upgrading pip: `pip install --upgrade pip`
- Use uv for faster installation: `uv pip install mdf_connect_client`

**Dataset validation failures:**
- Check file permissions
- Ensure no sensitive files in dataset
- Review file naming conventions

**Submission failures:**
- Verify MDF Connect Convert Globus Group membership
- Ensure Globus Connect Personal is running
- Check dataset path is accessible

## References

- [MDF Connect Client Documentation](https://mdf-connect-client.readthedocs.io/)
- [Materials Data Facility](https://materialsdatafacility.org/)
- [Globus Auth](https://www.globus.org/platform/services/auth)

## License

MIT
