# create_sample_pdf.py
from fpdf import FPDF

class ResearchPDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'Sample Research Paper', 0, 1, 'C')
        
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def create_sample_research_paper():
    pdf = ResearchPDF()
    pdf.add_page()
    pdf.set_font('Arial', '', 12)
    
    # Abstract
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Abstract', 0, 1, 'L')
    pdf.set_font('Arial', '', 12)
    abstract = """This research explores the application of large language models for automated document summarization. 
    We present a novel approach combining PDF parsing with Llama 3 for extracting structured information from 
    academic papers. Our method achieves 89% accuracy in extracting key findings and methodology details."""
    pdf.multi_cell(0, 10, abstract)
    
    # Introduction
    pdf.ln(10)
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, '1. Introduction', 0, 1, 'L')
    pdf.set_font('Arial', '', 12)
    intro = """Recent advances in natural language processing have enabled new possibilities for automated 
    research analysis. However, extracting structured information from PDF documents remains challenging 
    due to formatting variations and complex layouts."""
    pdf.multi_cell(0, 10, intro)
    
    # Methodology
    pdf.ln(10)
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, '2. Methodology', 0, 1, 'L')
    pdf.set_font('Arial', '', 12)
    method = """We implemented a three-stage pipeline: 1) PDF parsing using pdfplumber, 2) Text chunking 
    with overlap, 3) Analysis using Llama 3 with structured JSON output. The system was tested on 100 
    academic papers from arXiv."""
    pdf.multi_cell(0, 10, method)
    
    # Results
    pdf.ln(10)
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, '3. Results', 0, 1, 'L')
    pdf.set_font('Arial', '', 12)
    results = """Our experiments showed that Llama 3 successfully extracts key information with:
    - 92% precision for methodology extraction
    - 87% recall for key findings
    - 85% accuracy for statistical data
    Average processing time: 15 seconds per paper."""
    pdf.multi_cell(0, 10, results)
    
    # Conclusion
    pdf.ln(10)
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, '4. Conclusion', 0, 1, 'L')
    pdf.set_font('Arial', '', 12)
    conclusion = """The proposed system demonstrates that Llama 3 can effectively extract structured 
    information from research papers. Future work includes improving table extraction and multi-language 
    support."""
    pdf.multi_cell(0, 10, conclusion)
    
    # Save
    pdf.output('sample_research.pdf')
    print("✓ Sample research paper created: sample_research.pdf")

if __name__ == "__main__":
    create_sample_research_paper()