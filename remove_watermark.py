#!/usr/bin/env python3
"""
NCERT Watermark Remover

Removes NCERT watermarks from PDF files by identifying and eliminating
the largest embedded image (the watermark) that appears on every page.

The watermark characteristics:
- Image-based (not text)
- Transparent overlay
- Largest image in the PDF by pixel coverage
- Stored once as an object and referenced across all pages
- Appears on every single page
"""

import sys
import argparse
from pathlib import Path
import PyPDF2
import io


def get_largest_image_object(pdf_reader):
    """
    Find the largest image object in the PDF by analyzing all pages.
    
    Returns a tuple of (image_name, object_id) representing the watermark.
    The largest image is assumed to be the watermark.
    """
    image_sizes = {}  # {image_name: total_pixels}
    image_references = {}  # {image_name: object_id}
    
    for page_num in range(len(pdf_reader.pages)):
        page = pdf_reader.pages[page_num]
        
        if "/XObject" not in page["/Resources"]:
            continue
            
        xobjects = page["/Resources"]["/XObject"].get_object()
        
        for name, obj_ref in xobjects.items():
            obj = obj_ref.get_object()
            
            # Check if it's an image
            if obj["/Subtype"] == "/Image":
                image_name = str(name)
                width = obj["/Width"]
                height = obj["/Height"]
                pixels = width * height
                
                # Track image sizes and references
                if image_name not in image_sizes:
                    image_sizes[image_name] = pixels
                    image_references[image_name] = obj_ref.idnum
                else:
                    # Update if this instance is larger
                    image_sizes[image_name] = max(image_sizes[image_name], pixels)
    
    if not image_sizes:
        return None, None
    
    # Get the largest image (the watermark)
    largest_image = max(image_sizes, key=image_sizes.get)
    return largest_image, image_references[largest_image]


def remove_watermark_from_page(page, watermark_name, watermark_obj_id):
    """
    Remove the watermark image from a single page.
    
    Args:
        page: PyPDF2 page object
        watermark_name: Name/key of the watermark in XObjects
        watermark_obj_id: Object ID of the watermark
    """
    if "/Resources" not in page:
        return
    
    resources = page["/Resources"]
    
    if "/XObject" not in resources:
        return
    
    xobjects = resources["/XObject"].get_object()
    
    # Remove the watermark reference from this page
    if watermark_name in xobjects:
        del xobjects[watermark_name]


def remove_ncert_watermark(input_pdf_path, output_pdf_path):
    """
    Main function to remove NCERT watermark from PDF.
    
    Args:
        input_pdf_path: Path to input PDF file
        output_pdf_path: Path to output PDF file (watermark removed)
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Validate input file
        input_path = Path(input_pdf_path)
        if not input_path.exists():
            print(f"Error: Input PDF file not found: {input_pdf_path}")
            return False
        
        if not input_path.suffix.lower() == '.pdf':
            print(f"Error: Input file is not a PDF: {input_pdf_path}")
            return False
        
        # Open and read the PDF
        print(f"Opening PDF: {input_pdf_path}")
        with open(input_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            
            # Find the largest image (watermark)
            print("Analyzing pages to identify watermark...")
            watermark_name, watermark_obj_id = get_largest_image_object(pdf_reader)
            
            if watermark_name is None:
                print("Warning: No images found in PDF. Watermark may not be present.")
                return False
            
            print(f"Found watermark image: {watermark_name} (Object ID: {watermark_obj_id})")
            print(f"Processing {len(pdf_reader.pages)} pages...")
            
            # Create output PDF with watermark removed
            pdf_writer = PyPDF2.PdfWriter()
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                
                # Remove watermark from this page
                remove_watermark_from_page(page, watermark_name, watermark_obj_id)
                
                # Add the cleaned page to output
                pdf_writer.add_page(page)
                
                if (page_num + 1) % 10 == 0:
                    print(f"  Processed {page_num + 1}/{len(pdf_reader.pages)} pages")
            
            # Write output PDF
            output_path = Path(output_pdf_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            print(f"Writing cleaned PDF to: {output_pdf_path}")
            with open(output_path, 'wb') as output_file:
                pdf_writer.write(output_file)
            
            print("✓ Watermark removed successfully!")
            print(f"Output saved to: {output_pdf_path}")
            return True
            
    except Exception as e:
        print(f"Error processing PDF: {str(e)}", file=sys.stderr)
        return False


def main():
    """Parse arguments and run watermark removal."""
    parser = argparse.ArgumentParser(
        description='Remove NCERT watermark from PDF files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python remove_watermark.py input.pdf output.pdf
  python remove_watermark.py path/to/book.pdf path/to/book_cleaned.pdf
        '''
    )
    
    parser.add_argument(
        'input_pdf',
        help='Path to input PDF file (with watermark)'
    )
    parser.add_argument(
        'output_pdf',
        help='Path to output PDF file (watermark removed)'
    )
    
    args = parser.parse_args()
    
    # Run watermark removal
    success = remove_ncert_watermark(args.input_pdf, args.output_pdf)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
