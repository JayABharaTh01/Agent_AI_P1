"""
File Processor Module - Handles various file formats for input processing
"""
import os
import pandas as pd
from typing import Dict, List, Any, Optional
import tempfile
from docx import Document
import xlrd
import openpyxl
from pptx import Presentation
import PyPDF2
from tabulate import tabulate
import logging

class FileProcessor:
    """Processes various file formats and extracts content for analysis"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.supported_formats = {
            '.xlsx': 'Excel (OpenXML)',
            '.xls': 'Excel (Legacy)',
            '.docx': 'Word Document',
            '.pdf': 'PDF Document',
            '.pptx': 'PowerPoint Presentation',
            '.csv': 'CSV File'
        }

    def process_file(self, file_path: str, file_extension: str) -> Dict[str, Any]:
        """
        Process a file based on its extension and extract content

        Args:
            file_path: Path to the uploaded file
            file_extension: File extension (e.g., '.xlsx', '.docx')

        Returns:
            Dict containing extracted content and metadata
        """
        try:
            if file_extension.lower() == '.xlsx':
                return self._process_excel_openpyxl(file_path)
            elif file_extension.lower() == '.xls':
                return self._process_excel_xlrd(file_path)
            elif file_extension.lower() == '.docx':
                return self._process_word(file_path)
            elif file_extension.lower() == '.pdf':
                return self._process_pdf(file_path)
            elif file_extension.lower() == '.pptx':
                return self._process_powerpoint(file_path)
            elif file_extension.lower() == '.csv':
                return self._process_csv(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")

        except Exception as e:
            self.logger.error(f"Error processing file {file_path}: {str(e)}")
            raise

    def _process_excel_openpyxl(self, file_path: str) -> Dict[str, Any]:
        """Process Excel files (.xlsx) using openpyxl"""
        try:
            # Read all sheets
            excel_data = pd.read_excel(file_path, sheet_name=None, engine='openpyxl')

            content = []
            metadata = {
                'file_type': 'Excel (.xlsx)',
                'sheets': list(excel_data.keys()),
                'total_sheets': len(excel_data)
            }

            for sheet_name, df in excel_data.items():
                sheet_info = {
                    'sheet_name': sheet_name,
                    'rows': len(df),
                    'columns': len(df.columns),
                    'column_names': df.columns.tolist(),
                    'data_preview': df.head(10).to_dict('records') if len(df) > 0 else []
                }

                # Convert DataFrame to readable text
                if len(df) > 0:
                    table_text = tabulate(df.head(50), headers='keys', tablefmt='grid', showindex=False)
                    sheet_info['table_text'] = table_text
                else:
                    sheet_info['table_text'] = "Empty sheet"

                content.append(sheet_info)

            # Create a summary text for LLM processing
            summary_text = f"Excel file with {len(excel_data)} sheets:\n\n"
            for sheet_name, df in excel_data.items():
                summary_text += f"Sheet '{sheet_name}': {len(df)} rows, {len(df.columns)} columns\n"
                if len(df) > 0:
                    summary_text += f"Columns: {', '.join(df.columns.tolist())}\n"
                    summary_text += f"Sample data:\n{tabulate(df.head(5), headers='keys', tablefmt='simple')}\n\n"

            return {
                'content': content,
                'metadata': metadata,
                'summary_text': summary_text,
                'extracted_text': summary_text
            }

        except Exception as e:
            raise Exception(f"Error processing Excel file: {str(e)}")

    def _process_excel_xlrd(self, file_path: str) -> Dict[str, Any]:
        """Process legacy Excel files (.xls) using xlrd"""
        try:
            workbook = xlrd.open_workbook(file_path)
            content = []
            metadata = {
                'file_type': 'Excel (.xls)',
                'sheets': workbook.sheet_names(),
                'total_sheets': workbook.nsheets
            }

            summary_text = f"Excel file with {workbook.nsheets} sheets:\n\n"

            for sheet_idx in range(workbook.nsheets):
                sheet = workbook.sheet_by_index(sheet_idx)
                sheet_name = sheet.name

                # Extract data
                data = []
                for row_idx in range(min(sheet.nrows, 50)):  # Limit to first 50 rows
                    row_data = []
                    for col_idx in range(sheet.ncols):
                        cell_value = sheet.cell_value(row_idx, col_idx)
                        row_data.append(str(cell_value))
                    data.append(row_data)

                sheet_info = {
                    'sheet_name': sheet_name,
                    'rows': sheet.nrows,
                    'columns': sheet.ncols,
                    'data_preview': data[:10] if data else []
                }

                if data:
                    table_text = tabulate(data, tablefmt='grid')
                    sheet_info['table_text'] = table_text
                    summary_text += f"Sheet '{sheet_name}': {sheet.nrows} rows, {sheet.ncols} columns\n"
                    summary_text += f"Sample data:\n{tabulate(data[:5], tablefmt='simple')}\n\n"
                else:
                    sheet_info['table_text'] = "Empty sheet"

                content.append(sheet_info)

            return {
                'content': content,
                'metadata': metadata,
                'summary_text': summary_text,
                'extracted_text': summary_text
            }

        except Exception as e:
            raise Exception(f"Error processing legacy Excel file: {str(e)}")

    def _process_word(self, file_path: str) -> Dict[str, Any]:
        """Process Word documents (.docx)"""
        try:
            doc = Document(file_path)
            paragraphs = []

            for para in doc.paragraphs:
                if para.text.strip():  # Skip empty paragraphs
                    paragraphs.append(para.text.strip())

            # Extract tables if any
            tables_data = []
            for table_idx, table in enumerate(doc.tables):
                table_data = []
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells]
                    table_data.append(row_data)

                if table_data:
                    tables_data.append({
                        'table_index': table_idx,
                        'data': table_data,
                        'table_text': tabulate(table_data, tablefmt='grid')
                    })

            full_text = '\n\n'.join(paragraphs)
            metadata = {
                'file_type': 'Word Document (.docx)',
                'paragraphs': len(paragraphs),
                'tables': len(tables_data),
                'total_chars': len(full_text)
            }

            summary_text = f"Word document with {len(paragraphs)} paragraphs"
            if tables_data:
                summary_text += f" and {len(tables_data)} tables"
            summary_text += ":\n\n"

            if full_text:
                summary_text += f"Content:\n{full_text[:2000]}"
                if len(full_text) > 2000:
                    summary_text += "...\n\n"

            for table_info in tables_data:
                summary_text += f"Table {table_info['table_index'] + 1}:\n{table_info['table_text']}\n\n"

            return {
                'content': {
                    'paragraphs': paragraphs,
                    'tables': tables_data
                },
                'metadata': metadata,
                'summary_text': summary_text,
                'extracted_text': full_text
            }

        except Exception as e:
            raise Exception(f"Error processing Word document: {str(e)}")

    def _process_pdf(self, file_path: str) -> Dict[str, Any]:
        """Process PDF files"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                metadata = {
                    'file_type': 'PDF Document',
                    'pages': len(pdf_reader.pages),
                    'encrypted': pdf_reader.is_encrypted
                }

                if pdf_reader.is_encrypted:
                    raise Exception("PDF is encrypted and cannot be processed")

                extracted_text = ""
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text.strip():
                        extracted_text += f"\n--- Page {page_num + 1} ---\n{page_text}\n"

                summary_text = f"PDF document with {len(pdf_reader.pages)} pages:\n\n"
                summary_text += extracted_text[:3000]
                if len(extracted_text) > 3000:
                    summary_text += "..."

                return {
                    'content': {
                        'pages': len(pdf_reader.pages),
                        'text': extracted_text
                    },
                    'metadata': metadata,
                    'summary_text': summary_text,
                    'extracted_text': extracted_text
                }

        except Exception as e:
            raise Exception(f"Error processing PDF file: {str(e)}")

    def _process_powerpoint(self, file_path: str) -> Dict[str, Any]:
        """Process PowerPoint files (.pptx)"""
        try:
            presentation = Presentation(file_path)

            slides_content = []
            total_text = ""

            for slide_idx, slide in enumerate(presentation.slides):
                slide_text = ""
                slide_content = {
                    'slide_number': slide_idx + 1,
                    'shapes': []
                }

                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        slide_text += shape.text.strip() + "\n"
                        slide_content['shapes'].append({
                            'type': 'text',
                            'content': shape.text.strip()
                        })

                if slide_text:
                    slide_content['text'] = slide_text
                    total_text += f"\n--- Slide {slide_idx + 1} ---\n{slide_text}"
                    slides_content.append(slide_content)

            metadata = {
                'file_type': 'PowerPoint Presentation (.pptx)',
                'slides': len(presentation.slides),
                'slides_with_content': len(slides_content)
            }

            summary_text = f"PowerPoint presentation with {len(presentation.slides)} slides"
            if slides_content:
                summary_text += f" ({len(slides_content)} with content):\n\n{total_text[:2000]}"
                if len(total_text) > 2000:
                    summary_text += "..."

            return {
                'content': slides_content,
                'metadata': metadata,
                'summary_text': summary_text,
                'extracted_text': total_text
            }

        except Exception as e:
            raise Exception(f"Error processing PowerPoint file: {str(e)}")

    def _process_csv(self, file_path: str) -> Dict[str, Any]:
        """Process CSV files"""
        try:
            df = pd.read_csv(file_path)

            metadata = {
                'file_type': 'CSV File',
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist()
            }

            table_text = tabulate(df.head(50), headers='keys', tablefmt='grid', showindex=False)

            summary_text = f"CSV file with {len(df)} rows and {len(df.columns)} columns:\n"
            summary_text += f"Columns: {', '.join(df.columns.tolist())}\n\n"
            summary_text += f"Sample data:\n{tabulate(df.head(10), headers='keys', tablefmt='simple')}"

            return {
                'content': {
                    'data': df.to_dict('records'),
                    'table_text': table_text
                },
                'metadata': metadata,
                'summary_text': summary_text,
                'extracted_text': summary_text
            }

        except Exception as e:
            raise Exception(f"Error processing CSV file: {str(e)}")

    def get_supported_formats(self) -> Dict[str, str]:
        """Get list of supported file formats"""
        return self.supported_formats.copy()