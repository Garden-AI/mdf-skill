---
name: MDF Publishing
description: This skill should be used when the user asks to "publish to MDF", "submit dataset to Materials Data Facility", "publish materials dataset", "upload to Materials Data Facility", "share materials dataset", "use MDF Connect Client", "extract metadata from DOI", "extract metadata from PDF", "fetch DOI metadata", or mentions "MDF publishing workflow", "Globus dataset upload", "dataset publication", "doi.org API", "DataCite metadata", or needs help with materials science data publication.
version: 0.1.0
---

# MDF Publishing

## Overview

The Materials Data Facility (MDF) provides a platform for publishing and discovering materials science datasets. This skill guides the process of publishing datasets using the MDF Connect Client Python library, which handles authentication, metadata creation, and submission through Globus infrastructure.

Publishing to MDF involves:
1. Environment setup (virtual environment, dependencies, Globus Connect)
2. Authentication with Globus Auth
3. Metadata collection (DataCite format)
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

## Automatic Metadata Extraction

MDF Skill can automatically extract dataset metadata from PDFs (research papers) or DOIs, dramatically reducing manual data entry.

### From DOIs

If you have DOIs for related publications, the skill can fetch metadata from the doi.org API:

**Single DOI:**
```
Provide the DOI: 10.1038/s41586-023-12345-6
```

**Multiple DOIs:**
```
Provide DOIs (comma-separated):
10.1038/s41586-023-12345-6, 10.1016/j.jpowsour.2023.123456
```

**What gets extracted:**
- Title (from primary publication)
- Authors (with affiliations when available)
- Abstract/description
- Related DOIs list
- Publisher information
- Keywords (from subject metadata)
- Funding information (when available)

**doi.org API Usage:**

The skill fetches metadata using the doi.org content negotiation API:

```bash
# Fetch metadata as JSON (DataCite format)
curl -LH "Accept: application/vnd.citationstyles.csl+json" https://doi.org/10.1038/s41586-023-12345-6

# Fetch metadata as BibTeX
curl -LH "Accept: application/x-bibtex" https://doi.org/10.1038/s41586-023-12345-6
```

**Python example:**
```python
import requests

def fetch_doi_metadata(doi: str) -> dict:
    """Fetch metadata from doi.org for a given DOI."""
    url = f"https://doi.org/{doi}"
    headers = {"Accept": "application/vnd.citationstyles.csl+json"}

    response = requests.get(url, headers=headers, allow_redirects=True)
    response.raise_for_status()

    data = response.json()

    return {
        "title": data.get("title", ""),
        "authors": [
            f"{a.get('given', '')} {a.get('family', '')}".strip()
            for a in data.get("author", [])
        ],
        "abstract": data.get("abstract", ""),
        "publisher": data.get("publisher", ""),
        "doi": data.get("DOI", doi),
        "url": data.get("URL", f"https://doi.org/{doi}"),
        "keywords": data.get("subject", []),
        "container_title": data.get("container-title", ""),  # Journal name
        "published_date": data.get("issued", {}).get("date-parts", [[]])[0],
    }
```

### From PDFs

If you have a research paper PDF, the skill can extract metadata:

**Provide the PDF path:**
```
PDF path: /path/to/paper.pdf
```

**What gets extracted:**
- Title (from PDF metadata or first heading)
- Authors (from PDF metadata or parsed from content)
- Abstract (identified by heading or position)
- DOIs referenced in the paper
- Data availability statements (often contain dataset URLs)
- Supplementary data locations

**PDF Extraction approach:**

1. **PDF Metadata**: First checks embedded PDF metadata (title, author, subject, keywords)
2. **Text Extraction**: Uses `pdfplumber` or `PyMuPDF` to extract text
3. **Pattern Matching**: Identifies sections like "Abstract", "Data Availability", "Supplementary Information"
4. **DOI Detection**: Regex pattern `10\.\d{4,}/[^\s]+` finds embedded DOIs
5. **URL Extraction**: Identifies data repository URLs (Zenodo, Figshare, GitHub, etc.)

**Python example:**
```python
import re
import pdfplumber

def extract_pdf_metadata(pdf_path: str) -> dict:
    """Extract metadata from a research paper PDF."""
    metadata = {}

    with pdfplumber.open(pdf_path) as pdf:
        # Get embedded metadata
        info = pdf.metadata or {}
        metadata["title"] = info.get("Title", "")
        metadata["authors"] = info.get("Author", "").split(",")

        # Extract text from first few pages
        text = ""
        for page in pdf.pages[:5]:
            text += page.extract_text() or ""

        # Find DOIs
        doi_pattern = r'10\.\d{4,}/[^\s\]>)"]+'
        metadata["dois"] = list(set(re.findall(doi_pattern, text)))

        # Find data repository URLs
        repo_patterns = [
            r'https?://zenodo\.org/record/\d+',
            r'https?://figshare\.com/articles/[^\s]+',
            r'https?://github\.com/[^\s]+',
            r'https?://doi\.org/10\.\d+/[^\s]+',
        ]
        metadata["data_urls"] = []
        for pattern in repo_patterns:
            metadata["data_urls"].extend(re.findall(pattern, text))

        # Find abstract (simple heuristic)
        abstract_match = re.search(
            r'(?:Abstract|ABSTRACT)[:\s]*(.{100,2000}?)(?=\n\n|\bIntroduction\b|\bINTRODUCTION\b)',
            text,
            re.DOTALL
        )
        if abstract_match:
            metadata["abstract"] = abstract_match.group(1).strip()

    return metadata
```

### Combining Sources

The workflow supports combining metadata from multiple sources:

1. **Primary DOI** → Fetches authoritative metadata
2. **Additional DOIs** → Added to related_dois
3. **PDF** → Supplements with data availability info and additional DOIs
4. **Manual input** → Override or add any missing fields

Example workflow:
```
User: I want to publish my battery dataset. The paper DOI is 10.1038/s41586-023-12345-6

Claude: Let me fetch the metadata from that DOI...

[Fetches metadata]

I found the following information:
- Title: "High-Capacity Lithium-Ion Battery Cathodes"
- Authors: Jane Doe, John Smith (National Lab)
- Abstract: [200 words about the research]

I also found a data availability statement mentioning:
- Zenodo: https://zenodo.org/record/12345678
- GitHub: https://github.com/example/battery-data

Would you like me to:
1. Use this metadata as-is
2. Modify some fields
3. Add additional information
```

### Batch Publishing Multiple Datasets

When provided with multiple DOI + data location pairs, the workflow automatically handles batch publishing:

**Input format** (flexible - agent infers structure):
```
User: Publish these datasets to MDF:
- 10.1038/s41586-023-12345 - data at /projects/battery-xrd
- 10.1016/j.jpowsour.2023.456 - data at https://zenodo.org/record/789012
- 10.1021/acs.chemmater.2023.111 - data at alcf#eagle:/lus/theta/polymer-data
```

**Or as a table:**
```
User: Publish these to MDF:

| DOI | Data Location |
|-----|---------------|
| 10.1038/s41586-023-12345 | /projects/battery-xrd |
| 10.1016/j.jpowsour.2023.456 | zenodo:789012 |
```

**Workflow:**

1. **Parse input** - Extract DOI and data location pairs
2. **Fetch metadata for each** - Call doi.org API for each DOI
3. **Resolve data locations**:
   - Local paths → Globus Connect Personal
   - URLs → HTTPS data source
   - `endpoint#name:/path` → Remote Globus endpoint
   - `zenodo:ID` → Zenodo HTTPS URL
4. **Generate source names** - Derive from DOI or title (e.g., `battery-xrd-2023`)
5. **Present summary for confirmation**:
   ```
   Ready to publish 3 datasets:

   1. "High-Temperature XRD of Battery Cathodes"
      Authors: Jane Doe, John Smith
      Data: /projects/battery-xrd (local)
      Source name: battery-cathode-xrd-2023

   2. "Polymer Electrolyte Conductivity Measurements"
      Authors: Alice Johnson et al.
      Data: https://zenodo.org/record/789012
      Source name: polymer-electrolyte-2023

   3. "Thermal Stability of Solid Electrolytes"
      Authors: Bob Williams, Carol Davis
      Data: alcf#eagle:/lus/theta/polymer-data (remote)
      Source name: solid-electrolyte-thermal-2023

   Proceed with all 3? [Yes / Edit one / Cancel]
   ```
6. **Generate publishing script(s)**:
   - Single `publish_batch.py` with all datasets
   - Or individual scripts if data sources differ significantly

**Batch script structure:**
```python
from mdf_connect_client import MDFConnectClient

datasets = [
    {
        "title": "High-Temperature XRD of Battery Cathodes",
        "authors": ["Jane Doe", "John Smith"],
        "affiliations": "National Laboratory",
        "description": "...",
        "source_name": "battery-cathode-xrd-2023",
        "data_source": "local:/projects/battery-xrd",
        "related_dois": ["10.1038/s41586-023-12345"],
    },
    # ... more datasets
]

client = MDFConnectClient()

for dataset in datasets:
    client.create_dc_block(
        title=dataset["title"],
        authors=dataset["authors"],
        affiliations=dataset["affiliations"],
        description=dataset["description"],
        related_dois=dataset["related_dois"],
    )
    client.set_source_name(dataset["source_name"])
    client.add_data_source(resolve_data_source(dataset["data_source"]))
    client.set_organization("MDF Open")

    result = client.submit_dataset(update=False)
    print(f"✓ {dataset['source_name']}: {result['status_code']}")

    client.reset()  # Clear for next dataset
```

**Data location shorthand:**
- `/path/to/data` → Local (Globus Connect Personal)
- `https://...` → HTTPS URL
- `zenodo:12345` → `https://zenodo.org/record/12345`
- `figshare:12345` → Figshare URL
- `endpoint-id:/path` → Remote Globus endpoint by ID
- `alcf#eagle:/path` → Well-known endpoint by name

## Data Sources and Transfer

MDF supports multiple data source types beyond local Globus Connect Personal endpoints.

### Local Data (Globus Connect Personal)

For datasets on your local machine:

1. **Install Globus Connect Personal** from https://www.globus.org/globus-connect-personal
2. **Start the application** and note your endpoint ID
3. **Ensure the dataset path is accessible** to Globus Connect Personal

```python
from globus_sdk import LocalGlobusConnectPersonal

local_ep = LocalGlobusConnectPersonal()
endpoint_id = local_ep.endpoint_id
```

### Remote Data Sources

For large datasets or data hosted elsewhere, you can specify remote Globus endpoints directly:

**Supported Remote Sources:**

1. **Institutional Globus Endpoints**
   - Many universities and labs have shared Globus endpoints
   - Find your institution's endpoint at https://app.globus.org/file-manager
   - Example: `endpoint_id = "ddb59aef-6d04-11e5-ba46-22000b92c6ec"` (ALCF Eagle)

2. **Cloud Storage Endpoints**
   - AWS S3 via Globus S3 connector
   - Google Cloud Storage
   - Azure Blob Storage

3. **Data Repositories**
   - Zenodo (via HTTPS or Globus)
   - Figshare
   - Dryad
   - Domain-specific repositories

**Remote Endpoint Configuration:**

```python
from mdf_connect_client import MDFConnectClient
import html

client = MDFConnectClient()

# For remote Globus endpoints (not Globus Connect Personal)
remote_endpoint_id = "ddb59aef-6d04-11e5-ba46-22000b92c6ec"  # Example: ALCF Eagle
remote_path = "/projects/my_project/dataset"

# Add remote data source
client.add_data_source(
    f'https://app.globus.org/file-manager?origin_id={remote_endpoint_id}&origin_path={html.escape(remote_path)}'
)
```

**HTTPS Data Sources:**

For data accessible via HTTPS (smaller datasets):

```python
# Add HTTPS data source
client.add_data_source("https://example.com/data/my-dataset.zip")

# Or from data repositories
client.add_data_source("https://zenodo.org/record/12345678/files/dataset.zip")
```

### Finding Remote Data Locations

When metadata indicates remote data, the workflow helps identify and configure the source:

**From DOI Data Availability:**
```
DOI metadata indicates data at: https://zenodo.org/record/12345678

Options:
1. Use the Zenodo HTTPS URL directly
2. Look up the Zenodo Globus endpoint for faster transfer
3. Download locally first, then publish via Globus Connect Personal
```

**From PDF Data Availability Statement:**
```
PDF mentions data available at: ALCF Theta filesystem, path /projects/battery_data

This appears to be on the ALCF Theta Globus endpoint.
Endpoint ID: abc123-def456-...
Path: /projects/battery_data

Would you like to use this remote endpoint?
```

### Transfer Considerations

**Local Data (Globus Connect Personal):**
- Best for datasets < 10GB
- Requires GCP running during transfer
- Computer must stay on until transfer completes

**Remote Globus Endpoints:**
- Best for large datasets (10GB+)
- Data transfers server-to-server
- No local resources required
- Faster for institutional data

**HTTPS Sources:**
- Best for small, web-accessible datasets
- Simple URL, no Globus setup required
- Limited to datasets MDF can fetch directly

### Workflow with Remote Data

1. **Identify data location** from DOI/PDF metadata
2. **Determine endpoint type**:
   - Local → Use Globus Connect Personal
   - Remote institutional → Look up Globus endpoint ID
   - Web accessible → Use HTTPS URL
   - Cloud storage → Configure appropriate connector
3. **Configure data source** in publishing script
4. **Submit** → MDF handles the transfer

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

MDF requires DataCite metadata for dataset publication:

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
- Creates DataCite metadata block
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

Store frequently used metadata in `.claude/mdf-skill.local.md`:

```markdown
---
author:
  name: "Your Name"
  email: "your.email@institution.edu"
affiliation: "Your Institution"
organization: "MDF Open"
globus_endpoint: "endpoint-uuid-here"
---

# MDF Skill Settings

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
