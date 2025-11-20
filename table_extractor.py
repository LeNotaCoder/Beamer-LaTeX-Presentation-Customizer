"""
Module 3: Table extraction
"""
import re
from typing import List
from models import Table, Module3Output
from llm_wrapper import HuggingFaceLLM


class TableExtractor:
    """MODULE 3: Extract tables with buffering."""
    
    def __init__(self, llm: HuggingFaceLLM):
        self.llm = llm
        self.buffer: List[Table] = []
    
    def process_chunk(self, chunk: str, chunk_num: int) -> None:
        """Process a single chunk and accumulate to buffer."""
        print(f"\n[MODULE 3] TableExtractor: Processing chunk {chunk_num}...")
        tables = self._extract_regex_tables(chunk)
        self.buffer.extend(tables)
        print(f"  ✓ Extracted {len(tables)} tables from chunk {chunk_num}")
        print(f"  ✓ Buffer size: {len(self.buffer)} total tables")
    
    def get_output(self) -> Module3Output:
        """Return accumulated buffer as Module3Output."""
        print(f"\n[MODULE 3] Finalizing output with {len(self.buffer)} tables")
        return Module3Output(tables=self.buffer)
    
    @staticmethod
    def _extract_regex_tables(content: str) -> List[Table]:
        """Extract tables with regex heuristics (LaTeX tabular/table or pipe tables)."""
        tables: List[Table] = []
        if not content:
            return tables
        patterns = [
            r'\\begin\{table\}(.*?)\\end\{table\}',
            r'\\begin\{tabular\}(.*?)\\end\{tabular\}',
            r'\\begin\{longtable\}(.*?)\\end\{longtable\}',
            r'(\|[ \t\S]*\|(?:\n\|[ \t\S]*\|)+)'  # simple pipe table block
        ]
        
        seen = set()
        for pattern in patterns:
            for match in re.finditer(pattern, content, re.DOTALL):
                table_content = match.group(1).strip() if match.groups() else match.group(0)
                # find caption
                caption_match = re.search(r'\\caption\{([^}]+)\}', table_content)
                caption = caption_match.group(1).strip() if caption_match else "Table"
                key = (caption, table_content[:300])
                if key not in seen:
                    seen.add(key)
                    tables.append(Table(
                        caption=caption,
                        content=table_content[:1000],
                        section_title=None
                    ))
        return tables[:30]
