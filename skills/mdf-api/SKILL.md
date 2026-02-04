---
description: This skill should be used when the user asks about "MDF Connect Client API", "MDFConnectClient methods", "create_dc_block parameters", "MDF submission API", "mdf_connect_client usage", or needs reference documentation for the MDF Python client.
---

# MDF Connect Client API

Quick reference for the `mdf_connect_client` Python library.

## Installation

```bash
pip install mdf_connect_client globus-sdk
```

## Basic Usage

```python
from mdf_connect_client import MDFConnectClient
from globus_sdk import LocalGlobusConnectPersonal

client = MDFConnectClient()  # Opens browser for auth on first use
```

## Core Methods

### create_dc_block() - Required

Creates DataCite metadata block.

```python
client.create_dc_block(
    title='Dataset Title',                    # Required
    authors=['Jane Doe', 'John Smith'],       # Required, non-empty list
    affiliations='University Name',           # Required
    description='Detailed description...',    # Required
    related_dois=['10.1234/example'],         # Optional
    keywords=['battery', 'materials'],        # Optional
    funding=['DOE Grant DE-123']              # Optional
)
```

### set_source_name() - Required

Unique identifier for the dataset.

```python
client.set_source_name('my-dataset-2024')
```

**Rules:** lowercase, numbers, hyphens, underscores only. No spaces.

### add_data_source() - Required

Globus file manager URL pointing to data.

```python
url = f'https://app.globus.org/file-manager?origin_id={endpoint_id}&origin_path={path}'
client.add_data_source(url)
```

### set_organization() - Required

```python
client.set_organization("MDF Open")  # Standard for public datasets
```

### submit_dataset()

```python
result = client.submit_dataset(
    update=False,  # True to update existing dataset
    test=False     # True for test submission
)
print(result['source_id'], result['status_code'])  # 202 = success
```

## Optional Methods

### set_visibility()

```python
client.set_visibility(public=True, discoverable=True)  # Default
```

### add_custom_block()

```python
client.add_custom_block('experimental', {
    'temperature': 300,
    'pressure': 'ambient'
})
```

### check_status()

```python
status = client.check_status(result['source_id'])
```

### reset()

Clear client state for next submission (used in batch mode).

```python
client.reset()
```

## Complete Example

```python
from mdf_connect_client import MDFConnectClient
from globus_sdk import LocalGlobusConnectPersonal
from pathlib import Path
import html

# Initialize
local_ep = LocalGlobusConnectPersonal()
client = MDFConnectClient()

# Metadata
client.create_dc_block(
    title='Battery Cycling Data',
    authors=['Jane Researcher'],
    affiliations='National Lab',
    description='Electrochemical cycling data for NMC cathodes.',
    related_dois=['10.1234/paper']
)

# Configuration
client.set_source_name('nmc-cycling-2024')
client.set_organization("MDF Open")

# Data source
data_path = Path('/Users/jane/data/nmc-cycling')
url = f'https://app.globus.org/file-manager?origin_id={local_ep.endpoint_id}&origin_path={html.escape(str(data_path))}'
client.add_data_source(url)

# Submit
result = client.submit_dataset()
print(f"Success: {result['source_id']}")
```

## Error Handling

```python
from globus_sdk import GlobusError

try:
    result = client.submit_dataset()
except GlobusError as e:
    print(f"Globus error: {e}")
except ValueError as e:
    print(f"Validation error: {e}")
```

## Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| 400 Bad Request | Invalid metadata | Check required fields |
| 409 Conflict | Dataset exists | Use `update=True` or new source_name |
| Permission denied | Not in MDF group | Join MDF Connect Convert group |
