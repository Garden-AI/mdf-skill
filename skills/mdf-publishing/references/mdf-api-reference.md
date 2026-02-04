# MDF Connect Client API Reference

Complete API documentation for the MDF Connect Client Python library.

## Installation

```bash
pip install mdf_connect_client globus-sdk
```

## Core Classes

### MDFConnectClient

Main client for interacting with MDF submission API.

**Initialization:**
```python
from mdf_connect_client import MDFConnectClient

client = MDFConnectClient()
```

On first use, opens browser for Globus authentication. Credentials cached in `~/.globus/` for subsequent use.

**Authentication Methods:**
- Interactive browser flow (default)
- Refresh tokens (for automation)
- Client credentials (for services)

## Metadata Methods

### create_dc_block()

Creates Dublin Core metadata block (required for all submissions).

**Signature:**
```python
client.create_dc_block(
    title: str,
    authors: List[str],
    affiliations: str,
    description: str,
    related_dois: Optional[List[str]] = None,
    publisher: Optional[str] = None,
    publication_year: Optional[int] = None,
    keywords: Optional[List[str]] = None,
    funding: Optional[List[str]] = None
)
```

**Parameters:**

- `title` (required): Full dataset title
- `authors` (required): List of author names
- `affiliations` (required): Institution name(s)
- `description` (required): Detailed dataset description
- `related_dois` (optional): List of related publication DOIs
- `publisher` (optional): Publishing entity (defaults to "Materials Data Facility")
- `publication_year` (optional): Year of publication (defaults to current year)
- `keywords` (optional): List of keywords for discovery
- `funding` (optional): List of funding sources/grants

**Example:**
```python
client.create_dc_block(
    title='High-Throughput DFT Calculations of Battery Materials',
    authors=[
        'Jane Researcher',
        'John Scientist',
        'Alice Engineer'
    ],
    affiliations='National Lab, University Research Center',
    description='Comprehensive density functional theory calculations of lithium-ion battery cathode materials including structural, electronic, and thermodynamic properties.',
    related_dois=[
        '10.1016/j.jpowsour.2023.123456',
        '10.1038/s41586-023-12345-6'
    ],
    keywords=['DFT', 'battery materials', 'lithium-ion', 'cathodes'],
    funding=['DOE Grant DE-SC0012345', 'NSF Award 1234567']
)
```

### add_custom_block()

Adds custom metadata beyond Dublin Core.

**Signature:**
```python
client.add_custom_block(
    block_name: str,
    metadata: dict
)
```

**Example:**
```python
client.add_custom_block(
    'experimental_conditions',
    {
        'temperature_range': [250, 400],
        'pressure': 'ambient',
        'equipment': 'XRD Bruker D8'
    }
)
```

## Dataset Configuration Methods

### set_source_name()

Sets unique identifier for the dataset (required).

**Signature:**
```python
client.set_source_name(name: str)
```

**Requirements:**
- Lowercase letters, numbers, hyphens, underscores only
- No spaces or special characters
- Unique within your submissions
- Descriptive and meaningful

**Examples:**
```python
client.set_source_name('battery-dft-2024')
client.set_source_name('nmc_cycling_data_v2')
client.set_source_name('organic-photovoltaics-dataset')
```

### add_data_source()

Specifies data location (Globus endpoint URL).

**Signature:**
```python
client.add_data_source(url: str)
```

**URL Format:**
```
https://app.globus.org/file-manager?origin_id={endpoint_id}&origin_path={path}
```

**Example:**
```python
from globus_sdk import LocalGlobusConnectPersonal
from pathlib import Path, PurePosixPath
import html

# Get local endpoint
local_ep = LocalGlobusConnectPersonal()
endpoint_id = local_ep.endpoint_id

# Handle path (including Windows drives)
data_path = Path('/path/to/dataset')
if len(data_path.drive) > 0:
    globus_path = data_path.relative_to(data_path.drive + '/').as_posix()
    globus_path = PurePosixPath('/') / data_path.drive.rstrip(':') / globus_path
else:
    globus_path = data_path.absolute()

# Create URL
url = f'https://app.globus.org/file-manager?origin_id={endpoint_id}&origin_path={html.escape(str(globus_path))}'
client.add_data_source(url)
```

### set_organization()

Sets publishing organization (required).

**Signature:**
```python
client.set_organization(org: str)
```

**Common Values:**
- `"MDF Open"` - Public, open datasets
- Institution-specific organizations (if configured)

**Example:**
```python
client.set_organization("MDF Open")
```

### set_visibility()

Controls dataset visibility.

**Signature:**
```python
client.set_visibility(
    public: bool = True,
    discoverable: bool = True
)
```

**Parameters:**
- `public`: If True, dataset is publicly accessible
- `discoverable`: If True, dataset appears in MDF search

**Example:**
```python
# Public and discoverable (default)
client.set_visibility(public=True, discoverable=True)

# Public but not discoverable in search
client.set_visibility(public=True, discoverable=False)

# Private dataset
client.set_visibility(public=False, discoverable=False)
```

## Advanced Metadata Methods

### add_index()

Adds custom indexing information for search.

**Signature:**
```python
client.add_index(
    index_name: str,
    fields: dict
)
```

**Example:**
```python
client.add_index(
    'materials_properties',
    {
        'crystal_system': 'cubic',
        'space_group': 'Fm-3m',
        'band_gap_ev': 3.2,
        'formation_energy': -2.5
    }
)
```

### add_service()

Associates external services with the dataset.

**Signature:**
```python
client.add_service(
    service_name: str,
    service_data: dict
)
```

**Example:**
```python
client.add_service(
    'citrine',
    {
        'api_endpoint': 'https://api.citrine.io/datasets/123',
        'dataset_id': '456'
    }
)
```

### set_project()

Associates dataset with a project.

**Signature:**
```python
client.set_project(project_name: str)
```

**Example:**
```python
client.set_project('Battery Materials Initiative')
```

## Submission Methods

### submit_dataset()

Submits the dataset to MDF.

**Signature:**
```python
client.submit_dataset(
    update: bool = False,
    test: bool = False
) -> dict
```

**Parameters:**
- `update`: If True, updates existing dataset with same source_name
- `test`: If True, performs test submission without publishing

**Returns:**
Dictionary containing:
- `source_id`: Unique identifier for the submission
- `status_code`: HTTP status (202 = success)
- `message`: Status message

**Example:**
```python
# New submission
result = client.submit_dataset(update=False)
print(f"Source ID: {result['source_id']}")
print(f"Status: {result['status_code']}")

# Update existing dataset
result = client.submit_dataset(update=True)

# Test submission
result = client.submit_dataset(test=True)
```

### check_status()

Checks submission processing status.

**Signature:**
```python
client.check_status(source_id: str) -> dict
```

**Returns:**
Dictionary with processing status and details.

**Example:**
```python
status = client.check_status(result['source_id'])
print(f"Processing: {status['state']}")
```

## Globus Integration

### LocalGlobusConnectPersonal

Gets local Globus Connect Personal endpoint.

**Usage:**
```python
from globus_sdk import LocalGlobusConnectPersonal

local_ep = LocalGlobusConnectPersonal()
endpoint_id = local_ep.endpoint_id
endpoint_path = local_ep.endpoint_path
```

**Properties:**
- `endpoint_id`: UUID of local endpoint
- `endpoint_path`: Base path for endpoint

**Requirements:**
- Globus Connect Personal must be running
- Endpoint must be activated

### TransferClient

For advanced Globus operations.

**Usage:**
```python
from globus_sdk import TransferClient

tc = TransferClient()
endpoints = tc.endpoint_search('my endpoint')
```

## Error Handling

### Common Exceptions

**GlobusError:**
```python
from globus_sdk import GlobusError

try:
    client.submit_dataset()
except GlobusError as e:
    print(f"Globus error: {e}")
```

**ValidationError:**
```python
try:
    client.create_dc_block(
        title='Test',
        authors=[],  # Empty list causes error
        affiliations='Test',
        description='Test'
    )
except ValueError as e:
    print(f"Validation error: {e}")
```

### Best Practices

**Always validate before submission:**
```python
# Check required fields are set
if not client._dc_block:
    raise ValueError("Dublin Core block not created")
if not client._source_name:
    raise ValueError("Source name not set")
if not client._data_sources:
    raise ValueError("Data source not added")
if not client._organization:
    raise ValueError("Organization not set")
```

**Handle authentication errors:**
```python
try:
    client = MDFConnectClient()
except Exception as e:
    print("Authentication failed. Try:")
    print("1. Clear credentials: rm -rf ~/.globus")
    print("2. Re-authenticate through browser")
    raise
```

## Complete Example

```python
from mdf_connect_client import MDFConnectClient
from globus_sdk import LocalGlobusConnectPersonal, GlobusError
from pathlib import Path, PurePosixPath
import html

try:
    # Initialize
    local_ep = LocalGlobusConnectPersonal()
    endpoint_id = local_ep.endpoint_id
    client = MDFConnectClient()

    # Create metadata
    client.create_dc_block(
        title='Example Dataset',
        authors=['John Doe', 'Jane Smith'],
        affiliations='Research University',
        description='Comprehensive dataset of material properties.',
        related_dois=['10.1234/example.doi'],
        keywords=['materials', 'properties', 'database']
    )

    # Configure dataset
    client.set_source_name('example-dataset-v1')
    client.set_organization("MDF Open")
    client.set_visibility(public=True, discoverable=True)

    # Add data source
    data_path = Path('/Users/researcher/data/example-dataset')
    if len(data_path.drive) > 0:
        globus_path = data_path.relative_to(data_path.drive + '/').as_posix()
        globus_path = PurePosixPath('/') / data_path.drive.rstrip(':') / globus_path
    else:
        globus_path = data_path.absolute()

    url = f'https://app.globus.org/file-manager?origin_id={endpoint_id}&origin_path={html.escape(str(globus_path))}'
    client.add_data_source(url)

    # Submit
    result = client.submit_dataset(update=False)

    print(f"✓ Submission successful!")
    print(f"  Source ID: {result['source_id']}")
    print(f"  Status: {result['status_code']}")

except GlobusError as e:
    print(f"✗ Globus error: {e}")
    print("  Ensure Globus Connect Personal is running")

except ValueError as e:
    print(f"✗ Validation error: {e}")
    print("  Check that all required fields are set")

except Exception as e:
    print(f"✗ Unexpected error: {e}")
```

## Configuration Files

### Credentials Location

Globus credentials stored in:
```
~/.globus/
├── auth_tokens.json
└── transfer_tokens.json
```

To reset authentication:
```bash
rm -rf ~/.globus/
```

### Endpoint Configuration

Globus Connect Personal configuration:
```
~/.globusonline/
└── lta/
    └── config.json
```

## Version Information

Check installed versions:
```python
import mdf_connect_client
import globus_sdk

print(f"MDF Connect Client: {mdf_connect_client.__version__}")
print(f"Globus SDK: {globus_sdk.__version__}")
```

Minimum versions:
- `mdf_connect_client >= 0.4.0`
- `globus-sdk >= 3.0.0`
- `python >= 3.5`

## Additional Resources

- [MDF Connect Client Documentation](https://mdf-connect-client.readthedocs.io/)
- [Globus SDK Documentation](https://globus-sdk-python.readthedocs.io/)
- [MDF Search API](https://materialsdatafacility.org/api/)
