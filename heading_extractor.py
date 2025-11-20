"""
Module 1: Heading/Section extraction
"""
import re
from typing import List
from models import Section, Module1Output
from llm_wrapper import HuggingFaceLLM


class HeadingExtractor:
    """MODULE 1: Extract sections from raw text with buffering."""
    
    def __init__(self, llm: HuggingFaceLLM):
        self.llm = llm
        self.buffer: List[Section] = []
    
    def process_chunk(self, chunk: str, file_type: str, chunk_num: int) -> None:
        """Process a single chunk and accumulate to buffer."""
        print(f"\n[MODULE 1] HeadingExtractor: Processing chunk {chunk_num}...")
        sections = self._extract_sections_direct(chunk, file_type)
        self.buffer.extend(sections)
        print(f"  ✓ Extracted {len(sections)} sections from chunk {chunk_num}")
        print(f"  ✓ Buffer size: {len(self.buffer)} total sections")
    
    def get_output(self) -> Module1Output:
        """Return accumulated buffer as Module1Output."""
        print(f"\n[MODULE 1] Finalizing output with {len(self.buffer)} sections")
        return Module1Output(sections=self.buffer)
    
    @staticmethod
    def _extract_sections_direct(content: str, file_type: str) -> List[Section]:
        """Extract sections directly from content (.tex specific or fallback paragraphs)."""
        sections: List[Section] = []
        
        if file_type == "tex" and content:
            # Extract common sectioning commands
            # We capture \section, \subsection, \subsubsection
            pattern = r'\\(section|subsection|subsubsection)\*?\{([^}]+)\}'
            matches = list(re.finditer(pattern, content))
            if matches:
                # For each match, grab content until next section-like command
                for idx, match in enumerate(matches):
                    cmd = match.group(1)
                    title = match.group(2)
                    title = re.sub(r'\\[a-zA-Z]+\{([^}]*)\}', r'\1', title).strip()
                    start_pos = match.end()
                    end_pos = matches[idx + 1].start() if idx + 1 < len(matches) else len(content)
                    section_content = content[start_pos:end_pos]
                    # Minimal cleaning
                    summary = re.sub(r'\\[a-zA-Z]+\{[^}]*\}', '', section_content)
                    summary = re.sub(r'\[[^\]]*\]', '', summary)
                    summary = re.sub(r'\\', '', summary)
                    summary = ' '.join(summary.split())[:300]
                    level = 1 if cmd == "section" else (2 if cmd == "subsection" else 3)
                    sections.append(Section(
                        title=title or f"{cmd.title()} (unnamed)",
                        level=level,
                        summary=summary if summary else f"Content about {title}",
                        content=section_content[:1000]
                    ))
        
        if not sections and content:
            # Fallback: split by double newlines and take first line as title
            paragraphs = [p.strip() for p in re.split(r'\n\s*\n', content) if p.strip()]
            for i, para in enumerate(paragraphs[:20]):
                lines = [l.strip() for l in para.splitlines() if l.strip()]
                if lines:
                    title = lines[0][:80]
                    summary = ' '.join(lines)[:300]
                    sections.append(Section(
                        title=title or f"Section {i+1}",
                        level=1,
                        summary=summary,
                        content=para[:1000]
                    ))
        return sections
