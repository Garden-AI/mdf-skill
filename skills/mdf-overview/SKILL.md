---
description: This skill should be used when the user asks "what is MDF", "what is Materials Data Facility", "how do I publish to MDF", "MDF overview", "MDF introduction", or needs a general understanding of MDF publishing before starting the workflow.
---

# Materials Data Facility (MDF) Overview

MDF is a platform for publishing and discovering materials science datasets. It provides:
- **Citable DOIs** for datasets
- **Globus-based data transfer** for reliable uploads
- **Search and discovery** through MDF's web interface
- **Integration** with materials science tools and databases

## Quick Start

Run `/mdf` to start the publishing workflow. The command handles:
1. Environment validation
2. Metadata collection (manual, from DOI, or from PDF)
3. Data source configuration
4. Publishing script generation

## Prerequisites

- **Python 3.5+** with virtual environment
- **Packages**: `mdf_connect_client`, `globus-sdk`
- **Globus Connect Personal** (for local data)
- **MDF Group membership**: Join "MDF Connect Convert" at https://app.globus.org/groups

## What You Need

**For your dataset:**
- Organized directory with your data files
- README or documentation (recommended)
- No sensitive files (credentials, API keys)

**For metadata:**
- Title, authors, affiliation, description
- Related publication DOI (optional, but helps auto-fill metadata)

## Publishing Flow

```
/mdf → Check environment → Collect metadata → Configure data → Generate script → Run script
```

The generated `publish_to_mdf.py` script:
- Authenticates with Globus (browser opens first time)
- Uploads metadata to MDF
- Initiates data transfer
- Returns confirmation with source ID

## Data Source Options

| Source | Best For | Requirements |
|--------|----------|--------------|
| Local directory | Datasets < 10GB | Globus Connect Personal running |
| Remote Globus endpoint | Large datasets, HPC data | Endpoint ID and path |
| HTTPS URL | Already-hosted data | Direct download URL |

## After Publishing

- MDF processes your submission (may take time for large datasets)
- Dataset becomes searchable at https://materialsdatafacility.org
- You receive a citable DOI

## Getting Help

- **Troubleshooting**: Ask about specific errors
- **API details**: Ask about MDF Connect Client API
- **Metadata extraction**: Ask about DOI or PDF extraction
