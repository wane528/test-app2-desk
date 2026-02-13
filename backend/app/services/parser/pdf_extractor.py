"""
PDF 文本提取器
"""
import os
from typing import List, Dict, Any
from dataclasses import dataclass

import pypdf
import pdfplumber


@dataclass
class TextWithPage:
    """带页码的文本"""
    page_number: int
    text: str
    char_start: int
    char_end: int


class PDFExtractor:
    """PDF 文本提取器"""

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.pages_text: List[TextWithPage] = []
        self.char_offset = 0

    def extract_full_text(self) -> List[TextWithPage]:
        """提取全文文本（含页码信息）"""
        if self.pages_text:
            return self.pages_text

        # 使用 pypdf 提取文本（更准确）
        with open(self.pdf_path, 'rb') as file:
            pdf_reader = pypdf.PdfReader(file)

            for page_num, page in enumerate(pdf_reader.pages, 1):
                try:
                    text = page.extract_text()
                    if text:
                        text = text.strip()
                        if text:
                            char_start = self.char_offset
                            char_end = char_start + len(text)
                            self.pages_text.append(
                                TextWithPage(
                                    page_number=page_num,
                                    text=text,
                                    char_start=char_start,
                                    char_end=char_end,
                                )
                            )
                            self.char_offset = char_end
                except Exception as e:
                    print(f"提取第 {page_num} 页失败: {e}")
                    continue

        return self.pages_text

    def extract_tables(self) -> List[Dict[str, Any]]:
        """提取表格"""
        tables = []

        with pdfplumber.open(self.pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                try:
                    page_tables = page.extract_tables()
                    if page_tables:
                        for idx, table in enumerate(page_tables):
                            tables.append({
                                "page_number": page_num,
                                "table_index": idx,
                                "headers": table[0] if table else [],
                                "rows": table[1:] if len(table) > 1 else [],
                            })
                except Exception as e:
                    print(f"提取第 {page_num} 页表格失败: {e}")
                    continue

        return tables

    def get_full_text(self) -> str:
        """获取拼接后的全文"""
        if not self.pages_text:
            self.extract_full_text()
        return "\n".join([item.text for item in self.pages_text])
