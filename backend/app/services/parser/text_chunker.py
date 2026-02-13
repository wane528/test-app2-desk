"""
文本切块器
"""
import re
from typing import List, Dict, Tuple
from dataclasses import dataclass

from app.services.parser.pdf_extractor import PDFExtractor


@dataclass
class TextChunk:
    """文本切块"""
    chunk_id: str
    doc_id: str
    page_number: int
    section: str
    title: str
    text: str
    char_start: int
    char_end: int


class TextChunker:
    """文本切块器"""

    SECTION_MARKERS = {
        "MD&A": [
            "管理层讨论与分析",
            "经营情况讨论与分析",
            "董事会报告",
            "董事会经营讨论与分析",
        ],
        "RISK": [
            "风险因素",
            "可能面对的风险",
            "风险提示",
            "主要风险因素",
        ],
        "ACCOUNTING": [
            "重要会计政策",
            "会计政策",
            "会计政策变更",
            "重要会计估计",
        ],
        "SEGMENT": [
            "分部信息",
            "主营业务分行业",
            "主营业务分产品",
            "分部财务信息",
        ],
        "GOVERNANCE": [
            "公司治理",
            "内部控制",
            "公司治理结构",
        ],
    }

    def __init__(self, extractor: PDFExtractor):
        self.extractor = extractor
        self.sections: Dict[str, List[TextChunk]] = {
            name: [] for name in self.SECTION_MARKERS.keys()
        }

    def chunk_document(self, doc_id: str) -> List[TextChunk]:
        """将文档切块"""
        pages_text = self.extractor.extract_full_text()
        full_text = self.extractor.get_full_text()

        # 识别章节边界
        section_boundaries = self._identify_sections(full_text)

        # 按章节切块
        chunks = []
        for section_name, (start, end) in section_boundaries.items():
            section_text = full_text[start:end]
            section_chunks = self._chunk_section(
                doc_id=doc_id,
                section_name=section_name,
                text=section_text,
                global_start=start
            )
            chunks.extend(section_chunks)

        return chunks

    def _identify_sections(self, text: str) -> Dict[str, Tuple[int, int]]:
        """识别章节边界"""
        boundaries = {}
        text_lower = text.lower()

        for section_name, markers in self.SECTION_MARKERS.items():
            for marker in markers:
                # 查找章节标题
                pattern = rf"{re.escape(marker)}[^\n]*"
                match = re.search(pattern, text, re.IGNORECASE)

                if match:
                    start = match.start()
                    # 找到下一个章节的起始位置
                    end = len(text)
                    for other_markers in self.SECTION_MARKERS.values():
                        for other_marker in other_markers:
                            if other_marker == marker:
                                continue
                            other_match = re.search(
                                rf"{re.escape(other_marker)}[^\n]*",
                                text[start + len(marker):],
                                re.IGNORECASE
                            )
                            if other_match:
                                end = start + len(marker) + other_match.start()
                                break
                        if end < len(text) - len(marker):
                            break

                    boundaries[section_name] = (start, end)
                    break

        return boundaries

    def _chunk_section(
        self,
        doc_id: str,
        section_name: str,
        text: str,
        global_start: int
    ) -> List[TextChunk]:
        """按段落切块"""
        chunks = []

        # 按段落分割
        paragraphs = re.split(r'\n\s*\n', text.strip())

        for idx, para in enumerate(paragraphs):
            para = para.strip()
            if not para or len(para) < 50:  # 跳过太短的段落
                continue

            # 提取标题（第一行）
            lines = para.split('\n')
            title = lines[0].strip() if lines else ""
            content = '\n'.join(lines[1:]).strip() if len(lines) > 1 else para

            char_start = global_start + text.find(para)
            char_end = char_start + len(para)

            chunk = TextChunk(
                chunk_id=f"{doc_id}_{section_name}_{idx}",
                doc_id=doc_id,
                page_number=self._estimate_page_number(char_start),
                section=section_name,
                title=title,
                text=content,
                char_start=char_start,
                char_end=char_end,
            )
            chunks.append(chunk)

        return chunks

    def _estimate_page_number(self, char_pos: int) -> int:
        """根据字符位置估算页码"""
        pages_text = self.extractor.pages_text
        for page_text in reversed(pages_text):
            if char_pos >= page_text.char_start:
                return page_text.page_number
        return 1
