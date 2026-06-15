# research_summarizer.py
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
from tqdm import tqdm
import sys

from pdf_parser import PDFParser, extract_metadata_from_text
from llama_analyzer import LlamaAnalyzer
from config import SUMMARIES_DIR

class ResearchSummarizer:
    def __init__(self, model_name: str = "llama3:latest"):
        self.parser = None
        self.analyzer = LlamaAnalyzer(model_name)
        self.current_pdf_data = None
        
    def process_pdf(self, pdf_path: str) -> Dict:
        """Основной метод обработки PDF"""
        print(f"\n📄 Processing: {pdf_path}")
        
        # Шаг 1: Парсинг PDF
        print("📖 Parsing PDF...")
        self.parser = PDFParser(pdf_path)
        pdf_data = self.parser.parse()
        
        if not pdf_data["full_text"]:
            raise ValueError("Failed to extract text from PDF")
        
        print(f"   ✓ Extracted {len(pdf_data['full_text'])} characters")
        print(f"   ✓ {len(pdf_data['chunks'])} text chunks created")
        
        # Шаг 2: Извлечение метаданных
        print("🔍 Extracting metadata...")
        metadata = pdf_data["metadata"]
        text_metadata = extract_metadata_from_text(pdf_data["full_text"])
        metadata.update(text_metadata)
        
        # Шаг 3: Анализ через Llama 3
        print("🤖 Analyzing with Llama 3...")
        summary = self.analyzer.generate_summary(
            pdf_data["full_text"], 
            metadata
        )
        
        # Шаг 4: Детальный анализ чанков (опционально)
        if len(pdf_data["chunks"]) <= 10:
            print("🔬 Performing detailed chunk analysis...")
            chunk_results = []
            for i, chunk in enumerate(tqdm(pdf_data["chunks"][:5], desc="Analyzing chunks")):
                result = self.analyzer.analyze_chunk(chunk, f"Part {i+1}")
                chunk_results.append(result)
            
            insights = self.analyzer.extract_key_insights(chunk_results)
            summary["detailed_insights"] = insights
        
        # Шаг 5: Сохранение результатов
        result = {
            "file_info": {
                "name": pdf_data["file_name"],
                "size_kb": pdf_data["file_size"] / 1024,
                "num_pages": pdf_data["num_pages"],
                "num_chunks": len(pdf_data["chunks"])
            },
            "metadata": metadata,
            "summary": summary,
            "tables_found": len(pdf_data["tables"]),
            "processing_date": datetime.now().isoformat()
        }
        
        # Сохраняем JSON
        self._save_result(result, pdf_data["file_name"])
        
        self.current_pdf_data = result
        return result
    
    def _save_result(self, result: Dict, original_filename: str):
        """Сохраняет результат в JSON файл"""
        output_file = SUMMARIES_DIR / f"{Path(original_filename).stem}_summary.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Summary saved to: {output_file}")
        
        # Также сохраняем в читаемом формате
        readable_file = SUMMARIES_DIR / f"{Path(original_filename).stem}_readable.md"
        self._save_readable_summary(result, readable_file)
    
    def _save_readable_summary(self, result: Dict, output_path: Path):
        """Сохраняет читаемую версию в Markdown"""
        summary = result["summary"]
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f"# Research Summary: {summary.get('title', result['file_info']['name'])}\n\n")
            
            f.write(f"**Authors:** {', '.join(summary.get('authors', ['Unknown']))}\n\n")
            f.write(f"**Publication Date:** {summary.get('publication_date', 'Not specified')}\n\n")
            f.write(f"**Keywords:** {', '.join(summary.get('keywords', []))}\n\n")
            
            f.write("## Abstract\n\n")
            f.write(f"{summary.get('abstract', 'No abstract available')}\n\n")
            
            f.write("## Methodology\n\n")
            methodology = summary.get('methodology', {})
            f.write(f"**Approach:** {methodology.get('approach', 'Not specified')}\n\n")
            f.write("**Techniques:**\n")
            for technique in methodology.get('techniques', []):
                f.write(f"- {technique}\n")
            f.write("\n")
            
            f.write("## Results\n\n")
            results_section = summary.get('results', {})
            f.write("### Main Findings\n")
            for finding in results_section.get('main_findings', []):
                f.write(f"- {finding}\n")
            f.write("\n")
            
            if results_section.get('statistics'):
                f.write("### Key Statistics\n")
                for stat, value in results_section['statistics'].items():
                    f.write(f"- {stat}: {value}\n")
                f.write("\n")
            
            f.write("## Conclusions\n\n")
            for conclusion in summary.get('conclusions', []):
                f.write(f"- {conclusion}\n")
            f.write("\n")
            
            f.write("## Limitations\n\n")
            for limitation in summary.get('limitations', []):
                f.write(f"- {limitation}\n")
            f.write("\n")
            
            f.write("## Future Work\n\n")
            for future in summary.get('future_work', []):
                f.write(f"- {future}\n")
            f.write("\n")
            
            f.write("## Processing Metadata\n\n")
            f.write(f"- **Model used:** {summary.get('analysis_metadata', {}).get('model', 'Unknown')}\n")
            f.write(f"- **Processing date:** {result.get('processing_date', 'Unknown')}\n")
            f.write(f"- **Pages analyzed:** {result['file_info']['num_pages']}\n")
    
    def batch_process(self, pdf_folder: str):
        """Обрабатывает все PDF в папке"""
        folder = Path(pdf_folder)
        pdf_files = list(folder.glob("*.pdf"))
        
        if not pdf_files:
            print(f"No PDF files found in {pdf_folder}")
            return
        
        print(f"\n📚 Found {len(pdf_files)} PDF files to process")
        
        results = []
        for pdf_file in tqdm(pdf_files, desc="Processing PDFs"):
            try:
                result = self.process_pdf(str(pdf_file))
                results.append(result)
            except Exception as e:
                print(f"\n❌ Failed to process {pdf_file.name}: {e}")
                continue
        
        # Сохраняем общий отчет
        self._save_batch_report(results)
        
        return results
    
    def _save_batch_report(self, results: List[Dict]):
        """Сохраняет отчет по всем обработанным PDF"""
        report_file = SUMMARIES_DIR / "batch_report.json"
        
        report = {
            "total_processed": len(results),
            "processing_date": datetime.now().isoformat(),
            "documents": [
                {
                    "file": r["file_info"]["name"],
                    "title": r["summary"].get("title", "Unknown"),
                    "authors": r["summary"].get("authors", []),
                    "pages": r["file_info"]["num_pages"]
                }
                for r in results
            ]
        }
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n📊 Batch report saved to: {report_file}")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Research Summarizer with Llama 3")
    parser.add_argument("input", help="Path to PDF file or folder containing PDFs")
    parser.add_argument("--model", default="llama3:latest", help="Ollama model name")
    parser.add_argument("--output", help="Output directory", default=None)
    
    args = parser.parse_args()
    
    summarizer = ResearchSummarizer(model_name=args.model)
    
    input_path = Path(args.input)
    
    if input_path.is_file() and input_path.suffix.lower() == '.pdf':
        result = summarizer.process_pdf(str(input_path))
        
        # Выводим краткую выжимку
        print("\n" + "="*60)
        print("📊 SUMMARY EXTRACT")
        print("="*60)
        print(f"Title: {result['summary'].get('title', 'N/A')}")
        print(f"Authors: {', '.join(result['summary'].get('authors', ['N/A']))}")
        print(f"\nAbstract: {result['summary'].get('abstract', 'N/A')[:300]}...")
        print(f"\nMain Findings:")
        for finding in result['summary'].get('results', {}).get('main_findings', [])[:3]:
            print(f"  • {finding}")
        
    elif input_path.is_dir():
        summarizer.batch_process(str(input_path))
    else:
        print(f"Error: {args.input} is not a valid PDF file or directory")

if __name__ == "__main__":
    main()