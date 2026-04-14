#!/bin/bash
# Quick setup script for NCERT Watermark Remover

set -e

echo "🔧 Setting up NCERT Watermark Remover..."

# Create virtual environment
echo "📦 Creating Python virtual environment..."
python -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "📖 To use the tool:"
echo ""
echo "1. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Run the watermark remover:"
echo "   python remove_watermark.py input.pdf output.pdf"
echo ""
echo "3. Deactivate when done:"
echo "   deactivate"
echo ""
