# NCERT Watermark Remover

Remove NCERT watermarks from PDF files automatically.

## How It Works

The NCERT watermark has specific characteristics:
- **Image-based**: The watermark is an embedded image, not text
- **Largest image**: It covers the most pixels in the PDF
- **Transparent**: It's a transparent overlay
- **Single object**: Stored once as an object reference and reused across all pages
- **Universal**: Appears on every single page of the document

### Algorithm

1. **Scan all pages** to identify all embedded images and their dimensions
2. **Find the largest image** by pixel coverage (width × height)
3. **Identify the watermark** as the largest image in the PDF
4. **Remove references** to the watermark image from each page's resource dictionary
5. **Generate output** with the cleaned pages

## Installation

### Option 1: Direct Usage
```bash
pip install -r requirements.txt
python remove_watermark.py input.pdf output.pdf
```

### Option 2: Install as Package
```bash
pip install -e .
remove-watermark input.pdf output.pdf
```

## Usage

```bash
python remove_watermark.py <input_pdf> <output_pdf>
```

### Examples

```bash
# Basic usage
python remove_watermark.py book.pdf book_cleaned.pdf

# With full paths
python remove_watermark.py /path/to/input.pdf /path/to/output.pdf

# Using console command (after installation)
remove-watermark input.pdf output.pdf
```

## Requirements

- Python 3.7+
- PyPDF2 >= 3.0.0

## Features

✓ Automatically detects the watermark (no manual configuration needed)
✓ Processes multi-page PDFs efficiently
✓ Preserves all other content and formatting
✓ Handles PDFs with multiple images (identifies largest as watermark)
✓ Progress indication during processing
✓ Error handling and validation

## How to Run

1. **Ensure Python 3.7+ is installed**
   ```bash
   python --version
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the script**
   ```bash
   python remove_watermark.py input.pdf output.pdf
   ```

## Example Output

```
Opening PDF: book.pdf
Analyzing pages to identify watermark...
Found watermark image: /Im1 (Object ID: 12)
Processing 500 pages...
  Processed 10/500 pages
  Processed 20/500 pages
  ...
  Processed 500/500 pages
Writing cleaned PDF to: book_cleaned.pdf
✓ Watermark removed successfully!
Output saved to: book_cleaned.pdf
```

## Troubleshooting

### "No images found in PDF"
- The PDF might not have any embedded images
- The watermark might be drawn as vector graphics instead of an image

### Performance is slow
- Large PDFs (500+ pages) may take several minutes
- This is normal and expected

### Output PDF is corrupted
- Ensure the input PDF is not corrupted
- Try with a smaller PDF first to test

## Limitations

- Works best when the watermark is the **largest image** in the PDF
- Only removes embedded image watermarks (not vector/text-based watermarks)
- Requires the PDF to have embedded images with the same name across pages

## License

MIT

## Contributing

Feel free to submit issues and pull requests!
