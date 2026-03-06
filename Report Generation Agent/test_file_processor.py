#!/usr/bin/env python3
"""
Test script for file processing functionality
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.file_processor import FileProcessor

def test_file_processor():
    """Test the file processor"""
    print("Testing File Processor...")

    fp = FileProcessor()
    print("Supported formats:", list(fp.get_supported_formats().keys()))

    # Test with a simple CSV file if it exists
    test_files = [
        "requirements.txt",  # Test as text file
    ]

    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"\nTesting with {test_file}...")
            try:
                # This will fail for unsupported formats, but let's see
                result = fp.process_file(test_file, os.path.splitext(test_file)[1])
                print(f"Successfully processed {test_file}")
                print(f"Metadata: {result['metadata']}")
            except Exception as e:
                print(f"Error processing {test_file}: {e}")

if __name__ == "__main__":
    test_file_processor()