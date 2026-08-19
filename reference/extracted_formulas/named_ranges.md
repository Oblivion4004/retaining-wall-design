# Named Ranges

## Status

- UNVERIFIED: the provided Python Excel reader could not recover the workbook's named-range table from the legacy .xls file.
- Purpose: preserve the inventory structure and document the extraction limitation without inventing named ranges.

## Notes

No named ranges could be confidently extracted from the workbook with the available tooling. The workbook may contain named ranges that are not exposed through the current reader.
