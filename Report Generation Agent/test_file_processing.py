#!/usr/bin/env python3
"""
Test script for file processing functionality
This allows testing the file upload features without requiring a Gemini API key
"""
import os
import sys
import tempfile
import pandas as pd
from agents.file_processor import FileProcessor

def create_test_files():
    """Create some test files for demonstration"""
    test_dir = "test_files"
    os.makedirs(test_dir, exist_ok=True)

    # Create a test Excel file
    data = {
        'Name': ['Alice', 'Bob', 'Charlie', 'Diana'],
        'Age': [25, 30, 35, 28],
        'Department': ['HR', 'IT', 'Finance', 'Marketing'],
        'Salary': [50000, 60000, 70000, 55000]
    }
    df = pd.DataFrame(data)
    excel_path = os.path.join(test_dir, "test_data.xlsx")
    df.to_excel(excel_path, index=False)

    # Create a test CSV file
    csv_path = os.path.join(test_dir, "test_data.csv")
    df.to_csv(csv_path, index=False)

    print(f"Created test files:")
    print(f"  Excel: {excel_path}")
    print(f"  CSV: {csv_path}")

    return excel_path, csv_path

def test_file_processor():
    """Test the file processor with sample files"""
    print("🔍 Testing File Processor...")
    print("=" * 50)

    # Initialize file processor
    fp = FileProcessor()

    # Show supported formats
    print("📄 Supported file formats:")
    for ext, desc in fp.get_supported_formats().items():
        print(f"  {ext}: {desc}")
    print()

    # Create test files
    excel_path, csv_path = create_test_files()

    # Test Excel processing
    print("📊 Testing Excel file processing...")
    try:
        result = fp.process_file(excel_path, ".xlsx")
        print("✅ Excel processing successful!")
        print(f"   File type: {result['metadata']['file_type']}")
        print(f"   Rows: {result['metadata']['rows']}")
        print(f"   Columns: {result['metadata']['columns']}")
        print(f"   Column names: {', '.join(result['metadata']['column_names'])}")
        print("   Sample content preview:")
        print("   " + "\n   ".join(result['summary_text'].split('\n')[:5]))
    except Exception as e:
        print(f"❌ Excel processing failed: {e}")

    print()

    # Test CSV processing
    print("📋 Testing CSV file processing...")
    try:
        result = fp.process_file(csv_path, ".csv")
        print("✅ CSV processing successful!")
        print(f"   File type: {result['metadata']['file_type']}")
        print(f"   Rows: {result['metadata']['rows']}")
        print(f"   Columns: {result['metadata']['columns']}")
        print(f"   Column names: {', '.join(result['metadata']['column_names'])}")
        print("   Sample content preview:")
        print("   " + "\n   ".join(result['summary_text'].split('\n')[:5]))
    except Exception as e:
        print(f"❌ CSV processing failed: {e}")

    print()
    print("🎉 File processing tests completed!")
    print("\n💡 To use the full system with AI analysis:")
    print("   1. Get a Gemini API key from: https://makersuite.google.com/app/apikey")
    print("   2. Add it to your .env file: export GEMINI_API_KEY='your_key_here'")
    print("   3. Run: python start_server.py")
    print("   4. Open http://localhost:8000 in your browser")

if __name__ == "__main__":
    test_file_processor()