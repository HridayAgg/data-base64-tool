# data-base64-tool

A small, dependency-free base64 encode/decode CLI for Python 3.9+. Encoded
output wraps at 76 columns so it is safe to paste into files, mail and config;
decoding ignores whitespace and validates input before it reaches `base64`,
reporting whether the problem is the alphabet, the padding or the length.

## Usage

```console
$ printf 'hello world' | python3 -m base64tool encode
aGVsbG8gd29ybGQ=

$ printf 'aGVsbG8gd29ybGQ=' | python3 -m base64tool decode
hello world
```

Encode a file (or stdin when no file is given) with `encode`:

```console
$ python3 -m base64tool encode photo.png > photo.b64
$ python3 -m base64tool decode photo.b64 > photo.png
```

Wrapping defaults to 76 columns; pass `--wrap 0` for a single line or another
width:

```console
$ python3 -m base64tool encode --wrap 0 data.bin
```

Invalid input exits non-zero and names the offending position class:

```console
$ printf 'abc' | python3 -m base64tool decode
base64tool: invalid base64 (length): input length 3 is not a multiple of 4
$ echo $?
2
```

Classes are `alphabet` (a character outside `A-Z a-z 0-9 + / =`), `padding`
(misplaced or wrongly sized `=`) and `length` (a character count that cannot be
valid base64). A missing file exits `1`; a usage error exits `2`.

## Tests

```console
$ python3 -m pytest
$ python3 -m ruff check base64tool tests
```

The suite covers round-trips of arbitrary binary data, 76-column wrapping,
invalid-input classification, and the CLI end to end.

## Landing page

See [landing/index.html](landing/index.html).
