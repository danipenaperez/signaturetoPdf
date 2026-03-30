# PDF Signature Placer

Automatically places a signature image onto a PDF by locating a reference area using template matching.

## Requirements

- Docker

## Build

```bash
docker build -t sign-pdf .
```

## Usage

```bash
docker run --rm -v "$(pwd):/data" sign-pdf <input.pdf> <signature.png> <reference_crop.png>
```

| Argument | Description |
|---|---|
| `input.pdf` | The PDF file to sign |
| `signature.png` | The signature image to insert |
| `reference_crop.png` | A screenshot/crop of the exact area in the PDF where the signature should go |

The signed PDF is saved as `<input>_signed.pdf` in the same directory.

## Example

```bash
docker run --rm -v "$(pwd):/data" sign-pdf \
  sourceFiles/DiplomaProfileDaniel.pdf \
  sourceFiles/firmaDaniel.png \
  sourceFiles/placeholderFirma.png
```

## How to get the reference crop

Take a screenshot of the signature area in the PDF (e.g. the signature line or placeholder box) and save it as a PNG. The tool will search for that region across all pages and place the signature there automatically.

The matching is scale-invariant, so the crop can be taken at any zoom level or screen resolution.
