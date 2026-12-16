# UDiFF ZIP/CSV Envelope Validation

This parser stage validates the transport envelope and CSV structure without assuming the meaning, data type or requiredness of any NSE ISO field.

## Checks
- ZIP integrity and configured compressed/uncompressed size limits
- member-count limit and encrypted-member rejection
- exactly one safe CSV member
- UTF-8/UTF-8-BOM decoding
- non-empty, unique column names
- consistent row widths
- blank-row accounting

## Deliberate non-goals
- No assumed UDiFF version or field catalogue
- No field renaming or numeric/date coercion
- No assumptions about null sentinels, enum values or required fields
- No claim that a syntactically valid file is semantically valid for a particular segment

After the official Bhavcopy format workbook and matching sample archive have been inspected, add version-specific schema validators that pin expected field lists and types. Until then this layer only establishes a safe structural boundary.
