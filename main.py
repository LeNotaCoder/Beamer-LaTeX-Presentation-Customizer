#!/usr/bin/env python3
"""
SlideWeaver v4 — Extract → Summarize Each Chunk → 3 Modules → Combine → PPT → LLM Fix

Full, self-contained script (completed, polished).
Requirements:
    pip install pydantic requests pymupdf pdfplumber

Usage:
    python3 main.py process --input ./input.tex --out ./output --api-token hf_xxx
"""
import json
import sys
import argparse
import subprocess
from pathlib import Path

from data_extractor import DataExtractor
from data_chunker import DataChunker
from llm_wrapper import HuggingFaceLLM
from chunk_summarizer import ChunkSummarizer
from heading_extractor import HeadingExtractor
from equation_extractor import EquationExtractor
from table_extractor import TableExtractor
from latex_generator import LaTeXPPTGenerator
from latex_fixer import LaTeXFixer


def main():
    parser = argparse.ArgumentParser("slideweaver", 
        description="PDF/TEX → Chunk Summaries → 3 Modules → LLM PPT")
    subparsers = parser.add_subparsers(dest="cmd", required=True)
    
    proc = subparsers.add_parser("process", help="Process document to presentation")
    proc.add_argument("--input", "-i", required=True, help="Input PDF or TEX file")
    proc.add_argument("--out", "-o", default="./output", help="Output directory")
    proc.add_argument("--api-token", required=True, help="HuggingFace API token")
    proc.add_argument("--model", default="mistralai/Mistral-7B-Instruct-v0.1", 
                     help="Chat-compatible LLM model (e.g., mistralai/Mistral-7B-Instruct-v0.1)")
    proc.add_argument("--title", default="Presentation", help="Presentation title")
    proc.add_argument("--compile", action="store_true", help="Compile to PDF")
    proc.add_argument("--chunks", type=int, default=5, help="Number of chunks")
    proc.set_defaults(func=process_command)
    
    args = parser.parse_args()
    
    if not hasattr(args, 'func'):
        parser.print_help()
        sys.exit(1)
    
    args.func(args)


def process_command(args):
    """Execute the process command."""
    try:
        # STEP 1: Extract
        print("\n" + "="*70)
        print("SLIDEWEAVER v4 - EXTRACTING & PROCESSING")
        print("="*70)
        extracted = DataExtractor.load(args.input)
        
        llm = HuggingFaceLLM(args.api_token, args.model)
        
        # STEP 2: Chunk the data
        print("\n" + "="*70)
        print("CHUNKING DATA")
        print("="*70)
        chunks = DataChunker.chunk_data(extracted, args.chunks)
        
        # STEP 3: Summarize each chunk
        print("\n" + "="*70)
        print("SUMMARIZING EACH CHUNK WITH LLM")
        print("="*70)
        summarizer = ChunkSummarizer(llm)
        for i, chunk in enumerate(chunks, 1):
            summarizer.summarize_chunk(chunk, i)
        
        chunk_summaries = summarizer.get_all_summaries()
        
        # STEP 4-6: Run 3 extraction modules
        print("\n" + "="*70)
        print("RUNNING 3 EXTRACTION MODULES (SEQUENTIAL PROCESSING)")
        print("="*70)
        
        mod1_extractor = HeadingExtractor(llm)
        mod2_extractor = EquationExtractor(llm)
        mod3_extractor = TableExtractor(llm)
        
        for chunk_idx, chunk in enumerate(chunks, 1):
            print(f"\n{'='*70}")
            print(f"EXTRACTING FROM CHUNK {chunk_idx}/{len(chunks)}")
            print(f"{'='*70}")
            
            mod1_extractor.process_chunk(chunk, extracted.file_type, chunk_idx)
            mod2_extractor.process_chunk(chunk, chunk_idx)
            mod3_extractor.process_chunk(chunk, chunk_idx)
        
        print("\n" + "="*70)
        print("FINALIZING EXTRACTION BUFFERS")
        print("="*70)
        
        mod1 = mod1_extractor.get_output()
        mod2 = mod2_extractor.get_output()
        mod3 = mod3_extractor.get_output()
        
        # STEP 7: LLM generates LaTeX PPT from summaries + extracted data
        print("\n" + "="*70)
        print("GENERATING LATEX PRESENTATION FROM SUMMARIES")
        print("="*70)
        
        ppt_generator = LaTeXPPTGenerator(llm)
        latex_code = ppt_generator.generate(chunk_summaries, mod1, mod2, mod3, args.title)
        
        if not latex_code or len(latex_code) < 100:
            print("[ERROR] Failed to generate LaTeX code")
            sys.exit(1)
        
        # STEP 8: Validate/Fix LaTeX
        print("\n" + "="*70)
        print("VALIDATING & FIXING LATEX")
        print("="*70)
        
        fixer = LaTeXFixer(llm)
        fix_result = fixer.fix_and_validate(latex_code)
        latex_code = fix_result["fixed_code"]
        
        print(f"  ✓ Issues found and fixed (count): {fix_result['issues_found']}")
        
        # STEP 9: Save outputs
        print("\n" + "="*70)
        print("SAVING OUTPUT FILES")
        print("="*70)
        
        Path(args.out).mkdir(parents=True, exist_ok=True)
        
        # Save LaTeX
        tex_file = Path(args.out) / "presentation.tex"
        with open(tex_file, 'w', encoding='utf-8') as f:
            f.write(latex_code)
        print(f"\n✓ Saved LaTeX: {tex_file}")
        
        # Save chunk summaries
        summaries_file = Path(args.out) / "chunk_summaries.json"
        with open(summaries_file, 'w', encoding='utf-8') as f:
            json.dump([{
                "chunk_num": s.chunk_num,
                "original_length": s.original_length,
                "summary": s.summary,
                "key_points": s.key_points
            } for s in chunk_summaries], f, indent=2)
        print(f"✓ Saved summaries: {summaries_file}")
        
        # Save extraction summary
        summary_file = Path(args.out) / "summary.json"
        summary = {
            "title": args.title,
            "input_file": args.input,
            "chunks_processed": len(chunks),
            "chunk_summaries_count": len(chunk_summaries),
            "extraction": {
                "sections_found": len(mod1.sections),
                "equations_found": len(mod2.equations),
                "tables_found": len(mod3.tables)
            },
            "output": {
                "latex_file": str(tex_file),
                "latex_size_bytes": len(latex_code.encode('utf-8'))
            },
            "model_used": args.model,
            "validation_status": fix_result["status"],
            "validation_issues": fix_result.get("issues", [])
        }
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        print(f"✓ Saved summary: {summary_file}")
        
        # STEP 10: Optional PDF compilation
        if args.compile:
            print("\n" + "="*70)
            print("COMPILING LATEX TO PDF")
            print("="*70)
            try:
                print("  → Running pdflatex (first pass)...")
                result = subprocess.run(
                    ["pdflatex", "-interaction=nonstopmode", "-output-directory", 
                     args.out, str(tex_file)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=120
                )
                
                if result.returncode == 0:
                    print("  → Running pdflatex (second pass)...")
                    subprocess.run(
                        ["pdflatex", "-interaction=nonstopmode", "-output-directory", 
                         args.out, str(tex_file)],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        timeout=120
                    )
                    
                    pdf_path = Path(args.out) / "presentation.pdf"
                    if pdf_path.exists():
                        pdf_size = pdf_path.stat().st_size / (1024 * 1024)
                        print(f"✓ PDF compiled successfully: {pdf_path} ({pdf_size:.2f} MB)")
                    else:
                        print("! PDF compilation reported success but file not found")
                else:
                    print("! LaTeX compilation failed")
                    # Try to capture error tail from .log
                    log_file = Path(args.out) / "presentation.log"
                    if log_file.exists():
                        print("  → Check log file for details (last 40 lines):")
                        with open(log_file, 'r', encoding='utf-8', errors='replace') as f:
                            lines = f.readlines()
                            for line in lines[-40:]:
                                if 'Error' in line or 'error' in line or '!' in line:
                                    print(f"    {line.rstrip()}")
                    else:
                        # Print some process stderr
                        stderr = result.stderr.decode('utf-8', errors='replace') if result.stderr else ""
                        print("  → pdflatex stderr (truncated):")
                        print(stderr[:1000])
            
            except subprocess.TimeoutExpired:
                print("! PDF compilation timed out (>120s)")
            except FileNotFoundError:
                print("! pdflatex not found. Install LaTeX (e.g., texlive).")
            except Exception as e:
                print(f"! PDF compilation error: {e}")
        
        # Print final summary
        print("\n" + "="*70)
        print("✓✓✓ PIPELINE COMPLETE ✓✓✓")
        print("="*70)
        print(f"\n📊 PROCESSING SUMMARY:")
        print(f"  Input File: {args.input}")
        print(f"  Chunks: {len(chunks)}")
        print(f"  Summaries Generated: {len(chunk_summaries)}")
        print(f"  Sections Extracted: {len(mod1.sections)}")
        print(f"  Equations Found: {len(mod2.equations)}")
        print(f"  Tables Found: {len(mod3.tables)}")
        print(f"\n📁 OUTPUT FILES:")
        print(f"  LaTeX: {tex_file} ({len(latex_code)} chars)")
        print(f"  Summaries: {summaries_file}")
        print(f"  Summary: {summary_file}")
        if args.compile and Path(args.out).joinpath("presentation.pdf").exists():
            print(f"  PDF: {Path(args.out) / 'presentation.pdf'}")
        print(f"\n✅ All files saved to: {Path(args.out).absolute()}")
        print(f"🎉 Ready to use!")
    
    except FileNotFoundError as e:
        print(f"\n[FILE ERROR] {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"\n[VALUE ERROR] {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
