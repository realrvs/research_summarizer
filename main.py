# main.py
from research_summarizer import ResearchSummarizer
import sys

def interactive_mode():
    """Интерактивный режим"""
    print("\n" + "="*60)
    print("🔬 Research Summarizer with Llama 3")
    print("="*60)
    print("\nThis tool extracts structured JSON summaries from research papers.")
    
    summarizer = ResearchSummarizer()
    
    while True:
        print("\n" + "-"*40)
        print("Options:")
        print("1. Process a single PDF")
        print("2. Process all PDFs in a folder")
        print("3. Exit")
        
        choice = input("\nYour choice (1-3): ").strip()
        
        if choice == "1":
            pdf_path = input("PDF file path: ").strip()
            try:
                result = summarizer.process_pdf(pdf_path)
                print(f"\n✅ Success! Summary saved to output/summaries/")
                print(f"   Title: {result['summary'].get('title', 'N/A')}")
            except Exception as e:
                print(f"❌ Error: {e}")
        
        elif choice == "2":
            folder = input("Folder path: ").strip()
            try:
                results = summarizer.batch_process(folder)
                print(f"\n✅ Processed {len(results)} PDFs")
            except Exception as e:
                print(f"❌ Error: {e}")
        
        elif choice == "3":
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # CLI mode
        from research_summarizer import main
        main()
    else:
        # Interactive mode
        interactive_mode()