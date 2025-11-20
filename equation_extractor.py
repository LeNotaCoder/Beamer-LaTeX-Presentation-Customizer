"""
Module 2: Equation extraction
"""
import re
from typing import List
from models import Equation, Module2Output
from llm_wrapper import HuggingFaceLLM


class EquationExtractor:
    """MODULE 2: Extract equations with buffering."""
    
    def __init__(self, llm: HuggingFaceLLM):
        self.llm = llm
        self.buffer: List[Equation] = []
    
    def process_chunk(self, chunk: str, chunk_num: int) -> None:
        """Process a single chunk and accumulate to buffer."""
        print(f"\n[MODULE 2] EquationExtractor: Processing chunk {chunk_num}...")
        equations = self._extract_regex_equations(chunk)
        self.buffer.extend(equations)
        print(f"  ✓ Extracted {len(equations)} equations from chunk {chunk_num}")
        print(f"  ✓ Buffer size: {len(self.buffer)} total equations")
    
    def get_output(self) -> Module2Output:
        """Return accumulated buffer as Module2Output."""
        print(f"\n[MODULE 2] Finalizing output with {len(self.buffer)} equations")
        return Module2Output(equations=self.buffer)
    
    @staticmethod
    def _extract_regex_equations(content: str) -> List[Equation]:
        """Extract equations with regex (LaTeX and inline/delimited math)."""
        equations: List[Equation] = []
        if not content:
            return equations
        patterns = [
            r'\\\[(.*?)\\\]',
            r'\$\$(.*?)\$\$',
            r'\\begin\{equation\*?\}(.*?)\\end\{equation\*?\}',
            r'\\begin\{align\*?\}(.*?)\\end\{align\*?\}',
            r'\\begin\{multline\*?\}(.*?)\\end\{multline\*?\}',
            r'\$(.*?)\$'  # inline math (careful — may be noisy)
        ]
        
        seen = set()
        for pattern in patterns:
            for match in re.finditer(pattern, content, re.DOTALL):
                eq = match.group(1).strip()
                # Normalize whitespace
                eq_norm = re.sub(r'\s+', ' ', eq)
                if eq_norm and len(eq_norm) > 3 and eq_norm not in seen:
                    seen.add(eq_norm)
                    equations.append(Equation(
                        equation=eq_norm,
                        context="Extracted math expression",
                        section_title=None
                    ))
        # limit
        return equations[:50]
