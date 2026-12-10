---
id: data-base64-tool
title: A base64 encode/decode CLI with line wrapping
stack: python
priority: 3
status: draft
acceptance:
  - encode then decode round-trips arbitrary bytes exactly, including binary data
  - encoded output wraps at 76 columns with a trailing newline
  - invalid base64 input exits non-zero naming the offending position class (length/padding/alphabet)
  - `python3 -m pytest` covers round-trips, wrapping and invalid-input handling
---

## What it is

A CLI that base64-encodes or decodes files/stdin, wraps encoded output at 76 columns (file-safe), and validates input on decode with a clear error for invalid base64.

## Prove

Prove: `python3 -m pytest` passes; include a README section with usage examples.
