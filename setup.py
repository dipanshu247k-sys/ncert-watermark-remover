#!/usr/bin/env python3
"""
Setup script for NCERT Watermark Remover
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ncert-watermark-remover",
    version="1.0.0",
    author="Your Name",
    description="Remove NCERT watermarks from PDF files",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ncert-watermark-remover",
    py_modules=["remove_watermark"],
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
    install_requires=[
        "PyPDF2>=3.0.0",
    ],
    entry_points={
        "console_scripts": [
            "remove-watermark=remove_watermark:main",
        ],
    },
)
