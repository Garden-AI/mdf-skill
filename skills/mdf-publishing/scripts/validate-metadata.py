#!/usr/bin/env python3
"""
MDF Metadata Validation Script

Validates metadata completeness and correctness before MDF submission.
Checks required fields, format rules, and provides recommendations.

Usage:
    python validate-metadata.py --title "Dataset Title" --authors "Author1,Author2" ...

Or import and use programmatically:
    from validate_metadata import validate_metadata
    issues = validate_metadata(metadata_dict)
"""

import argparse
import re
import sys
from typing import Dict, List, Optional


class MetadataIssue:
    """Represents a metadata validation issue."""

    def __init__(self, field: str, severity: str, message: str):
        self.field = field
        self.severity = severity  # 'error', 'warning', 'info'
        self.message = message

    def __str__(self):
        symbol = {
            'error': '✗',
            'warning': '⚠',
            'info': 'ℹ'
        }.get(self.severity, '•')
        return f"{symbol} [{self.severity.upper()}] {self.field}: {self.message}"


def validate_title(title: Optional[str]) -> List[MetadataIssue]:
    """Validate dataset title."""
    issues = []

    if not title:
        issues.append(MetadataIssue('title', 'error', 'Title is required'))
        return issues

    if len(title.strip()) < 10:
        issues.append(MetadataIssue(
            'title', 'warning',
            f'Title is very short ({len(title)} chars). Consider making it more descriptive.'
        ))

    if len(title) > 200:
        issues.append(MetadataIssue(
            'title', 'warning',
            f'Title is very long ({len(title)} chars). Consider shortening.'
        ))

    if title.isupper():
        issues.append(MetadataIssue(
            'title', 'info',
            'Title is all uppercase. Consider using title case.'
        ))

    return issues


def validate_authors(authors: Optional[List[str]]) -> List[MetadataIssue]:
    """Validate authors list."""
    issues = []

    if not authors:
        issues.append(MetadataIssue('authors', 'error', 'Authors list is required'))
        return issues

    if not isinstance(authors, list):
        issues.append(MetadataIssue(
            'authors', 'error',
            'Authors must be a list of names'
        ))
        return issues

    if len(authors) == 0:
        issues.append(MetadataIssue(
            'authors', 'error',
            'Authors list cannot be empty'
        ))

    for i, author in enumerate(authors):
        if not author or not author.strip():
            issues.append(MetadataIssue(
                f'authors[{i}]', 'error',
                'Author name cannot be empty'
            ))

        if len(author.strip()) < 3:
            issues.append(MetadataIssue(
                f'authors[{i}]', 'warning',
                f'Author name very short: "{author}"'
            ))

    return issues


def validate_affiliations(affiliations: Optional[str]) -> List[MetadataIssue]:
    """Validate affiliations."""
    issues = []

    if not affiliations:
        issues.append(MetadataIssue(
            'affiliations', 'error',
            'Affiliations are required'
        ))
        return issues

    if len(affiliations.strip()) < 5:
        issues.append(MetadataIssue(
            'affiliations', 'warning',
            'Affiliations seem very short. Provide full institution name.'
        ))

    return issues


def validate_description(description: Optional[str]) -> List[MetadataIssue]:
    """Validate dataset description."""
    issues = []

    if not description:
        issues.append(MetadataIssue(
            'description', 'error',
            'Description is required'
        ))
        return issues

    desc_len = len(description.strip())

    if desc_len < 50:
        issues.append(MetadataIssue(
            'description', 'warning',
            f'Description is very short ({desc_len} chars). Provide detailed information about:'
            '\n        - Dataset contents\n        - Methodology\n        - Data formats'
            '\n        - Intended use'
        ))

    if desc_len > 5000:
        issues.append(MetadataIssue(
            'description', 'info',
            f'Description is very long ({desc_len} chars). Consider moving details to README.'
        ))

    # Check for common missing information
    keywords = ['method', 'data', 'format', 'contain', 'include']
    if not any(word in description.lower() for word in keywords):
        issues.append(MetadataIssue(
            'description', 'info',
            'Consider describing methodology, data formats, and contents.'
        ))

    return issues


def validate_source_name(source_name: Optional[str]) -> List[MetadataIssue]:
    """Validate source name format."""
    issues = []

    if not source_name:
        issues.append(MetadataIssue(
            'source_name', 'error',
            'Source name is required'
        ))
        return issues

    # Check format rules
    if not re.match(r'^[a-z0-9_-]+$', source_name):
        issues.append(MetadataIssue(
            'source_name', 'error',
            'Source name must be lowercase with only letters, numbers, hyphens, and underscores'
        ))

    if ' ' in source_name:
        issues.append(MetadataIssue(
            'source_name', 'error',
            'Source name cannot contain spaces'
        ))

    if source_name != source_name.lower():
        issues.append(MetadataIssue(
            'source_name', 'error',
            'Source name must be all lowercase'
        ))

    if len(source_name) < 5:
        issues.append(MetadataIssue(
            'source_name', 'warning',
            'Source name is very short. Use a descriptive identifier.'
        ))

    if len(source_name) > 100:
        issues.append(MetadataIssue(
            'source_name', 'warning',
            f'Source name is very long ({len(source_name)} chars).'
        ))

    return issues


def validate_dois(dois: Optional[List[str]]) -> List[MetadataIssue]:
    """Validate DOI format."""
    issues = []

    if not dois:
        return issues  # DOIs are optional

    if not isinstance(dois, list):
        issues.append(MetadataIssue(
            'related_dois', 'error',
            'DOIs must be provided as a list'
        ))
        return issues

    doi_pattern = r'^10\.\d{4,}/[^\s]+$'

    for i, doi in enumerate(dois):
        if not doi.strip():
            issues.append(MetadataIssue(
                f'related_dois[{i}]', 'warning',
                'Empty DOI in list'
            ))
            continue

        # Check if full URL was provided instead of DOI
        if 'doi.org' in doi or 'http' in doi:
            issues.append(MetadataIssue(
                f'related_dois[{i}]', 'error',
                f'Provide DOI identifier only, not full URL: "{doi}"'
                '\n        Example: Use "10.1234/example" not "https://doi.org/10.1234/example"'
            ))

        elif not re.match(doi_pattern, doi):
            issues.append(MetadataIssue(
                f'related_dois[{i}]', 'warning',
                f'DOI format may be invalid: "{doi}". Should start with "10."'
            ))

    return issues


def validate_organization(organization: Optional[str]) -> List[MetadataIssue]:
    """Validate organization."""
    issues = []

    if not organization:
        issues.append(MetadataIssue(
            'organization', 'error',
            'Organization is required'
        ))
        return issues

    # Check for common valid organizations
    valid_orgs = ['MDF Open', 'MDF']

    if organization not in valid_orgs:
        issues.append(MetadataIssue(
            'organization', 'info',
            f'Organization "{organization}" is not standard. '
            f'Typically use "MDF Open" for public datasets.'
        ))

    return issues


def validate_metadata(metadata: Dict) -> List[MetadataIssue]:
    """
    Validate complete metadata dictionary.

    Args:
        metadata: Dictionary containing metadata fields

    Returns:
        List of MetadataIssue objects
    """
    issues = []

    # Validate each field
    issues.extend(validate_title(metadata.get('title')))
    issues.extend(validate_authors(metadata.get('authors')))
    issues.extend(validate_affiliations(metadata.get('affiliations')))
    issues.extend(validate_description(metadata.get('description')))
    issues.extend(validate_source_name(metadata.get('source_name')))
    issues.extend(validate_dois(metadata.get('related_dois')))
    issues.extend(validate_organization(metadata.get('organization')))

    return issues


def print_validation_report(issues: List[MetadataIssue]):
    """Print formatted validation report."""
    errors = [i for i in issues if i.severity == 'error']
    warnings = [i for i in issues if i.severity == 'warning']
    infos = [i for i in issues if i.severity == 'info']

    print("=" * 60)
    print("MDF Metadata Validation Report")
    print("=" * 60)
    print()

    if errors:
        print(f"ERRORS ({len(errors)}):")
        for issue in errors:
            print(f"  {issue}")
        print()

    if warnings:
        print(f"WARNINGS ({len(warnings)}):")
        for issue in warnings:
            print(f"  {issue}")
        print()

    if infos:
        print(f"SUGGESTIONS ({len(infos)}):")
        for issue in infos:
            print(f"  {issue}")
        print()

    print("=" * 60)
    if errors:
        print("✗ VALIDATION FAILED - Fix errors before submitting")
        print("=" * 60)
        return False
    elif warnings:
        print("⚠ VALIDATION PASSED WITH WARNINGS")
        print("=" * 60)
        return True
    else:
        print("✓ VALIDATION PASSED")
        print("=" * 60)
        return True


def main():
    """Command-line interface for metadata validation."""
    parser = argparse.ArgumentParser(
        description='Validate MDF dataset metadata before submission'
    )

    parser.add_argument('--title', required=True, help='Dataset title')
    parser.add_argument('--authors', required=True,
                        help='Comma-separated list of authors')
    parser.add_argument('--affiliations', required=True,
                        help='Institution affiliations')
    parser.add_argument('--description', required=True,
                        help='Dataset description')
    parser.add_argument('--source-name', required=True,
                        help='Source identifier (lowercase, no spaces)')
    parser.add_argument('--organization', default='MDF Open',
                        help='Publishing organization (default: MDF Open)')
    parser.add_argument('--related-dois', default=None,
                        help='Comma-separated list of related DOIs')

    args = parser.parse_args()

    # Parse arguments into metadata dict
    metadata = {
        'title': args.title,
        'authors': [a.strip() for a in args.authors.split(',')],
        'affiliations': args.affiliations,
        'description': args.description,
        'source_name': args.source_name,
        'organization': args.organization,
    }

    if args.related_dois:
        metadata['related_dois'] = [d.strip() for d in args.related_dois.split(',')]

    # Validate
    issues = validate_metadata(metadata)

    # Print report
    success = print_validation_report(issues)

    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
