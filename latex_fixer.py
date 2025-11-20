"""
LaTeX validation and fixing utilities
"""
import re
from typing import List
from llm_wrapper import HuggingFaceLLM


class LaTeXFixer:
    """Use LLM heuristics and light LLM assistance to fix LaTeX code."""
    
    def __init__(self, llm: HuggingFaceLLM):
        self.llm = llm
    
    def fix_and_validate(self, latex_code: str) -> dict:
        """Attempt to validate and fix common LaTeX issues."""
        print("\n[FIX & VALIDATE] Validating LaTeX code...")
        issues = self._basic_validate(latex_code)
        fixed_code = latex_code
        if issues:
            print(f"  ! Found {len(issues)} issues: {issues}")
            fixed_code = self._apply_fixes(fixed_code, issues)
            # Re-validate after basic fixes
            issues_after = self._basic_validate(fixed_code)
            if issues_after:
                # Try asking the LLM to fix remaining issues (best-effort)
                prompt = f"""I have the following LaTeX code which fails some basic checks: {issues_after}.
Please output a corrected and compilable LaTeX code only (no commentary). LaTeX:
{fixed_code[:4000]}
"""
                response = self.llm.generate(prompt, max_tokens=2000)
                if response and "\\documentclass" in response:
                    fixed_code = response[response.find("\\documentclass"):].strip()
                    issues_after = self._basic_validate(fixed_code)
                issues = issues_after
            else:
                issues = []
        else:
            print("  ✓ LaTeX code appears valid (basic checks passed).")
        status = "valid" if not issues else "fixed" if latex_code != fixed_code else "issues_remaining"
        return {
            "status": status,
            "issues_found": len(issues),
            "issues": issues,
            "fixed_code": fixed_code
        }
    
    @staticmethod
    def _basic_validate(latex_code: str) -> List[str]:
        """Check for common LaTeX issues (very lightweight)."""
        issues: List[str] = []
        if not latex_code or not isinstance(latex_code, str):
            issues.append("Empty or invalid LaTeX code")
            return issues
        # Balanced braces check (naive)
        if latex_code.count('{') != latex_code.count('}'):
            issues.append("Unbalanced braces")
        # Matched begin/end environment count (naive)
        begins = len(re.findall(r'\\begin\{', latex_code))
        ends = len(re.findall(r'\\end\{', latex_code))
        if begins != ends:
            issues.append("Unmatched begin/end environments")
        # Documentclass presence
        if '\\documentclass' not in latex_code:
            issues.append("Missing \\documentclass")
        # Begin/End document
        if '\\begin{document}' not in latex_code:
            issues.append("Missing \\begin{document}")
        if '\\end{document}' not in latex_code:
            issues.append("Missing \\end{document}")
        return issues
    
    @staticmethod
    def _apply_fixes(latex_code: str, issues: List[str]) -> str:
        """Apply deterministic fixes for some common issues."""
        code = latex_code
        # Fix missing documentclass
        if "Missing \\documentclass" in issues:
            header = "\\documentclass[aspectratio=169]{beamer}\n\\usetheme{Madrid}\n\n"
            # Insert at top if missing
            code = header + code
        # Fix unbalanced braces: add closing braces at end (conservative)
        if "Unbalanced braces" in issues:
            open_count = code.count('{')
            close_count = code.count('}')
            if open_count > close_count:
                code = code + '}' * (open_count - close_count)
            elif close_count > open_count:
                # Can't safely remove braces; leave for LLM
                pass
        # Fix missing begin/end document
        if "Missing \\begin{document}" in issues:
            if '\\begin{document}' not in code:
                # Try to insert before first frame or first \section or after preamble
                insert_at = code.find('\\begin{document}')
                if insert_at == -1:
                    # find end of preamble heuristically (last \\usepackage or \\usetheme)
                    m = list(re.finditer(r'\\(usepackage|usetheme)\b', code))
                    if m:
                        last = m[-1]
                        pos = code.find('\n', last.end())
                        insert_pos = pos + 1 if pos != -1 else last.end()
                    else:
                        insert_pos = 0
                    code = code[:insert_pos] + "\n\\begin{document}\n" + code[insert_pos:]
        if "Missing \\end{document}" in issues:
            if not code.rstrip().endswith('\\end{document}'):
                code = code.rstrip() + "\n\n\\end{document}\n"
        # Fix unmatched begin/end in simple cases: if begins > ends, append missing ends
        begins = len(re.findall(r'\\begin\{', code))
        ends = len(re.findall(r'\\end\{', code))
        if begins > ends:
            code += ("\n" + "\\end{document}\n") * (begins - ends)
        return code
