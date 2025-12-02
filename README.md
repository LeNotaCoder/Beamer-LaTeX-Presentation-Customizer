# SlideWeaver v4

Extract → Summarize Each Chunk → 3 Modules → Combine → PPT → LLM Fix

## Overview

SlideWeaver v4 is a tool that processes PDF or TEX documents and generates Beamer presentations automatically using LLM-powered summarization and extraction.

## Project Structure

```
slideweaver/
├── main.py                  # Main entry point and CLI
├── models.py                # Pydantic data models
├── data_extractor.py        # PDF/TEX extraction
├── data_chunker.py          # Data chunking utilities
├── llm_wrapper.py           # HuggingFace LLM interface
├── chunk_summarizer.py      # Chunk summarization
├── heading_extractor.py     # Module 1: Section extraction
├── equation_extractor.py    # Module 2: Equation extraction
├── table_extractor.py       # Module 3: Table extraction
├── latex_generator.py       # LaTeX presentation generation
├── latex_fixer.py           # LaTeX validation and fixing
└── README.md               # This file
```

## Requirements

```bash
pip install pydantic requests pymupdf pdfplumber
```

## Usage

```bash
python3 main.py process --input ./input.tex --out ./output --api-token hf_xxx
```

### Options

- `--input, -i`: Input PDF or TEX file (required)
- `--out, -o`: Output directory (default: ./output)
- `--api-token`: HuggingFace API token (required)
- `--model`: LLM model to use (default: mistralai/Mistral-7B-Instruct-v0.1)
- `--title`: Presentation title (default: Presentation)
- `--compile`: Compile LaTeX to PDF (requires pdflatex)
- `--chunks`: Number of chunks to split data into (default: 5)

## Architecture
![Architecture](block.png)

## Pipeline Steps

1. **Extract**: Read PDF or TEX file line by line
2. **Chunk**: Split data into manageable chunks
3. **Summarize**: Generate LLM summaries for each chunk
4. **Extract Modules**: Run 3 extraction modules
   - Module 1: Sections/headings
   - Module 2: Equations
   - Module 3: Tables
5. **Generate**: Create LaTeX Beamer presentation
6. **Validate**: Fix common LaTeX issues
7. **Output**: Save LaTeX, summaries, and optionally compile to PDF

## Output Files

- `presentation.tex`: Generated LaTeX file
- `chunk_summaries.json`: Summaries of each chunk
- `summary.json`: Overall processing summary
- `presentation.pdf`: Compiled PDF (if --compile flag used)
