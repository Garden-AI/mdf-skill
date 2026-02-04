# MDF Skill

Claude Code plugin for publishing materials science datasets to the Materials Data Facility (MDF).

## Overview

MDF Skill simplifies dataset publishing to MDF with:

- **Single command workflow** - `/mdf` handles everything from setup to script generation
- **Automatic metadata extraction** from DOIs and PDFs
- **Multiple data sources** - Local, remote Globus endpoints, HTTPS URLs
- **Dataset validation** before publishing
- **Context-efficient design** - Modular skills load only when needed

## Quick Start

```
/mdf
```

That's it. The command guides you through:
1. Environment check
2. Metadata collection (manual, DOI, or PDF)
3. Data source configuration
4. Script generation

Then run: `python publish_to_mdf.py`

## Structure

```
mdf-skill/
├── commands/
│   └── mdf.md              # Single entry point
├── skills/
│   ├── mdf-overview/       # General MDF introduction
│   ├── mdf-metadata-extraction/  # DOI/PDF extraction
│   ├── mdf-data-sources/   # Data source configuration
│   └── mdf-api/            # API reference
├── agents/
│   └── dataset-validator.md
├── examples/
│   └── example-publishing-script.py
├── scripts/
│   ├── check-environment.sh
│   └── validate-metadata.py
└── references/
    └── troubleshooting.md
```

## Prerequisites

- **Python 3.5+** with virtual environment
- **Packages**: `pip install mdf_connect_client globus-sdk`
- **Globus Connect Personal** (for local data uploads)
- **MDF Group membership**: Join "MDF Connect Convert" at https://app.globus.org/groups

## Features

### Command

**`/mdf`** - Interactive publishing workflow
- Validates environment automatically
- Extracts metadata from DOIs or PDFs
- Supports local, remote, and HTTPS data sources
- Generates ready-to-run Python script

### Skills (load automatically when needed)

| Skill | Triggers on |
|-------|-------------|
| mdf-overview | "what is MDF", "how do I publish" |
| mdf-metadata-extraction | DOI/PDF extraction questions |
| mdf-data-sources | Globus endpoint, data location questions |
| mdf-api | API reference, method questions |

### Agent

**dataset-validator** - Validates dataset structure before publishing
- Checks for sensitive files
- Validates file organization
- Ensures metadata completeness

## Data Sources

| Type | Best For | Example |
|------|----------|---------|
| Local | < 10GB datasets | `/Users/me/data` |
| Remote Globus | Large/HPC data | `alcf#eagle:/proj/data` |
| HTTPS | Already-hosted | `https://zenodo.org/record/123` |

## Settings

Store defaults in `.claude/mdf-skill.local.md`:

```yaml
---
author:
  name: "Your Name"
affiliation: "Your Institution"
organization: "MDF Open"
---
```

## Installation

```bash
# From local directory
claude --plugin-dir /path/to/mdf-skill

# Or add to .claude/settings.json
```

## References

- [MDF Connect Client Docs](https://mdf-connect-client.readthedocs.io/)
- [Materials Data Facility](https://materialsdatafacility.org/)
- [Globus](https://www.globus.org/)

## License

MIT
