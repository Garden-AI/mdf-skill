---
description: This skill should be used when the user asks about "Globus data sources", "remote Globus endpoint", "HTTPS data source", "configure data path for MDF", "Globus Connect Personal setup", "upload from HPC", "Zenodo to MDF", or needs help configuring where MDF should pull data from.
---

# MDF Data Sources Configuration

MDF can pull data from multiple source types. Choose based on dataset size and location.

## Local Data (Globus Connect Personal)

**Best for:** Datasets < 10GB on your local machine

**Requirements:**
- Globus Connect Personal installed and running
- Dataset path accessible to GCP

**Setup:**
```python
from globus_sdk import LocalGlobusConnectPersonal
from pathlib import Path, PurePosixPath
import html

# Get local endpoint
local_ep = LocalGlobusConnectPersonal()
endpoint_id = local_ep.endpoint_id

# Configure path (handles Windows drives)
data_path = Path('/path/to/dataset')

if len(data_path.drive) > 0:  # Windows
    globus_path = data_path.relative_to(data_path.drive + '/').as_posix()
    globus_path = PurePosixPath('/') / data_path.drive.rstrip(':') / globus_path
else:
    globus_path = data_path.absolute()

# Create data source URL
url = f'https://app.globus.org/file-manager?origin_id={endpoint_id}&origin_path={html.escape(str(globus_path))}'
client.add_data_source(url)
```

**Windows path conversion:**
- `C:\Users\data\dataset` → `/C/Users/data/dataset`

**Troubleshooting:**
- Check GCP is running: Look for system tray icon
- Verify path is in GCP's accessible folders
- Computer must stay on during transfer

## Remote Globus Endpoints

**Best for:** Large datasets (10GB+), HPC systems, institutional storage

**Common endpoints:**
- ALCF (Argonne): `ddb59aef-6d04-11e5-ba46-22000b92c6ec`
- NERSC: Check https://app.globus.org/file-manager
- University HPC: Search by institution name

**Setup:**
```python
# No LocalGlobusConnectPersonal needed
remote_endpoint_id = "ddb59aef-6d04-11e5-ba46-22000b92c6ec"
remote_path = "/projects/my_project/dataset"

url = f'https://app.globus.org/file-manager?origin_id={remote_endpoint_id}&origin_path={html.escape(remote_path)}'
client.add_data_source(url)
```

**Finding your endpoint:**
1. Go to https://app.globus.org/file-manager
2. Search for your institution
3. Copy the endpoint UUID from the URL

**Advantages:**
- Server-to-server transfer (no local resources)
- Faster for large datasets
- Works even if your computer is off

## HTTPS URLs

**Best for:** Already-hosted data on web repositories

**Supported sources:**
- Zenodo: `https://zenodo.org/record/12345678/files/dataset.zip`
- Figshare: `https://figshare.com/articles/.../files/...`
- Any direct download URL

**Setup:**
```python
# Simple - just add the URL
client.add_data_source("https://zenodo.org/record/12345678/files/dataset.zip")
```

**Requirements:**
- URL must be publicly accessible
- Should be a direct download link (not a landing page)

## Data Location Shorthand

When specifying data locations, these formats are recognized:

| Format | Example | Type |
|--------|---------|------|
| `/path/to/data` | `/Users/me/dataset` | Local (GCP) |
| `https://...` | `https://zenodo.org/...` | HTTPS |
| `zenodo:ID` | `zenodo:12345678` | Zenodo shorthand |
| `figshare:ID` | `figshare:12345` | Figshare shorthand |
| `endpoint-id:/path` | `abc123-def:/data` | Remote Globus |
| `name#endpoint:/path` | `alcf#eagle:/proj` | Named endpoint |

## Choosing a Source Type

| Consideration | Local | Remote | HTTPS |
|---------------|-------|--------|-------|
| Dataset size | < 10GB | Any | < 5GB |
| Transfer speed | Depends on upload | Fast | Medium |
| Setup complexity | Medium | Low | Low |
| Computer must stay on | Yes | No | No |
| Best for | Personal data | HPC data | Published data |

## Batch Publishing with Mixed Sources

Different datasets can use different source types:

```python
datasets = [
    {"source_name": "local-xrd", "data": "/local/path"},      # Local
    {"source_name": "hpc-sim", "data": "alcf#eagle:/proj"},   # Remote
    {"source_name": "zenodo-ref", "data": "zenodo:12345"},    # HTTPS
]

for ds in datasets:
    client.add_data_source(resolve_data_source(ds["data"]))
    # ... rest of metadata
    client.submit_dataset()
    client.reset()
```
