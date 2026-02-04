#!/usr/bin/env python3
"""
Example MDF Dataset Publishing Script

This script demonstrates a complete workflow for publishing a materials science
dataset to the Materials Data Facility (MDF) using the MDF Connect Client.

Prerequisites:
- Python 3.5+
- mdf_connect_client installed
- globus-sdk installed
- Globus Connect Personal running
- MDF Connect Convert Globus Group membership

Usage:
    python example-publishing-script.py
"""

from mdf_connect_client import MDFConnectClient
from globus_sdk import LocalGlobusConnectPersonal, GlobusError
from pathlib import Path, PurePosixPath
import html
import sys

def main():
    print("=" * 60)
    print("MDF Dataset Publishing Script")
    print("=" * 60)
    print()

    # =================================================================
    # Step 1: Initialize Globus Connect Personal Endpoint
    # =================================================================
    print("[1/6] Initializing Globus Connect Personal endpoint...")
    try:
        local_ep = LocalGlobusConnectPersonal()
        source_endpoint = local_ep.endpoint_id
        print(f"✓ Endpoint ID: {source_endpoint}")
    except Exception as e:
        print(f"✗ Error: {e}")
        print("\nTroubleshooting:")
        print("  - Ensure Globus Connect Personal is running")
        print("  - Check endpoint in https://app.globus.org/file-manager")
        sys.exit(1)

    # =================================================================
    # Step 2: Initialize MDF Connect Client
    # =================================================================
    print("\n[2/6] Initializing MDF Connect Client...")
    print("(Browser may open for Globus authentication)")
    try:
        client = MDFConnectClient()
        print("✓ Client initialized and authenticated")
    except Exception as e:
        print(f"✗ Error: {e}")
        print("\nTroubleshooting:")
        print("  - Clear credentials: rm -rf ~/.globus")
        print("  - Ensure you have valid Globus Auth credentials")
        print("  - Check internet connectivity")
        sys.exit(1)

    # =================================================================
    # Step 3: Create Dublin Core Metadata Block
    # =================================================================
    print("\n[3/6] Creating dataset metadata...")

    # Dataset metadata - CUSTOMIZE THESE VALUES
    title = "Example NMC Battery Cycling Dataset"
    authors = [
        "Jane Researcher",
        "John Scientist",
        "Alice Engineer"
    ]
    affiliations = "National Laboratory, University Research Center"
    description = """
    This dataset contains electrochemical cycling data for NMC
    (Nickel Manganese Cobalt Oxide) lithium-ion battery cathode materials.

    The dataset includes:
    - Voltage profiles for different C-rates
    - Capacity fade over 1000+ cycles
    - Temperature-dependent performance data
    - Material characterization (XRD, SEM)

    Testing was performed at 25°C with standard charging protocols.
    Data is provided in JSON format with accompanying metadata.
    """
    related_dois = [
        "10.1016/j.jpowsour.2023.123456"  # Example related publication
    ]
    keywords = [
        "battery",
        "lithium-ion",
        "NMC",
        "cathode",
        "cycling",
        "electrochemistry"
    ]

    try:
        client.create_dc_block(
            title=title,
            authors=authors,
            affiliations=affiliations,
            description=description,
            related_dois=related_dois,
            keywords=keywords
        )
        print("✓ Metadata created:")
        print(f"  Title: {title}")
        print(f"  Authors: {', '.join(authors)}")
        print(f"  Keywords: {', '.join(keywords)}")
    except Exception as e:
        print(f"✗ Error creating metadata: {e}")
        sys.exit(1)

    # =================================================================
    # Step 4: Set Source Name
    # =================================================================
    print("\n[4/6] Setting source identifier...")

    # Source name - CUSTOMIZE THIS
    # Rules: lowercase, hyphens/underscores only, no spaces
    source_name = "nmc-battery-cycling-2024"

    try:
        client.set_source_name(source_name)
        print(f"✓ Source name: {source_name}")
    except Exception as e:
        print(f"✗ Error setting source name: {e}")
        print("\nSource name requirements:")
        print("  - Lowercase letters only")
        print("  - Numbers, hyphens, underscores allowed")
        print("  - No spaces or special characters")
        sys.exit(1)

    # =================================================================
    # Step 5: Configure Data Source Path
    # =================================================================
    print("\n[5/6] Configuring data source...")

    # Dataset path - CUSTOMIZE THIS
    # Use absolute path to your dataset directory
    data_path = Path.home() / "datasets" / "nmc-battery-cycling"

    # Verify path exists
    if not data_path.exists():
        print(f"✗ Error: Dataset path does not exist: {data_path}")
        print("\nPlease update the data_path variable to point to your dataset")
        sys.exit(1)

    # Convert path to Globus-compatible format
    # This handles Windows drive letters correctly
    if len(data_path.drive) > 0:
        # Windows: C:\path\to\data -> /C/path/to/data
        globus_path = data_path.relative_to(data_path.drive + '/').as_posix()
        globus_path = PurePosixPath('/') / data_path.drive.rstrip(':') / globus_path
    else:
        # Unix-like: /path/to/data -> /path/to/data
        globus_path = data_path.absolute()

    # Construct Globus file manager URL
    data_url = (
        f'https://app.globus.org/file-manager?'
        f'origin_id={source_endpoint}&'
        f'origin_path={html.escape(str(globus_path))}'
    )

    try:
        client.add_data_source(data_url)
        print(f"✓ Data path: {data_path}")
        print(f"  Globus path: {globus_path}")
    except Exception as e:
        print(f"✗ Error adding data source: {e}")
        sys.exit(1)

    # =================================================================
    # Step 6: Set Organization and Submit
    # =================================================================
    print("\n[6/6] Submitting dataset to MDF...")

    # Organization - typically "MDF Open" for public datasets
    organization = "MDF Open"

    try:
        client.set_organization(organization)
        print(f"  Organization: {organization}")

        # Submit the dataset
        # Set update=False for new datasets
        # Set update=True to update an existing dataset
        print("  Submitting...")
        result = client.submit_dataset(update=False)

        print("\n" + "=" * 60)
        print("✓ SUBMISSION SUCCESSFUL")
        print("=" * 60)
        print(f"Source ID: {result.get('source_id', 'N/A')}")
        print(f"Status: {result.get('status_code', 'N/A')}")

        if result.get('status_code') == 202:
            print("\nDataset accepted for processing.")
            print("Processing may take some time for large datasets.")
            print("\nNext steps:")
            print("  1. MDF will process and index your dataset")
            print("  2. Dataset will become discoverable in MDF search")
            print("  3. A citable DOI will be assigned")
            print("  4. Check status at https://materialsdatafacility.org/")

    except GlobusError as e:
        print(f"\n✗ Globus Error: {e}")
        print("\nTroubleshooting:")
        print("  - Verify Globus Connect Personal is running")
        print("  - Check endpoint has access to dataset path")
        print("  - Ensure dataset path exists and is readable")
        sys.exit(1)

    except ValueError as e:
        print(f"\n✗ Validation Error: {e}")
        print("\nTroubleshooting:")
        print("  - Check all required metadata fields are provided")
        print("  - Verify source name follows naming rules")
        print("  - Ensure organization is valid")
        sys.exit(1)

    except Exception as e:
        print(f"\n✗ Unexpected Error: {e}")
        print("\nPlease check:")
        print("  - All prerequisites are met")
        print("  - Internet connectivity")
        print("  - MDF service status")
        sys.exit(1)

    print()


if __name__ == '__main__':
    main()
