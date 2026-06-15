# pdf_parser.py
import pdfplumber
import PyPDF2
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from tqdm import tqdm
import re
from config import MAX_PAGES, CHUNK_SIZE, OVERLAP_SIZE

class PDFParser:
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self.metadata = {}
        self.full_text = ""
        self.pages_text = []
        
    def parse(self) -> Dict:
        """Основной метод парсинга PDF"""
        result = {
            "file_name": self.file_path.name,
            "file_size": self.file_path.stat().st_size,
            "num_pages": 0,
            "metadata": {},
            "full_text": "",
            "chunks": [],
            "tables": []
        }
        
        try:
            # Используем pdfplumber для лучшего извлечения текста
            with pdfplumber.open(self.file_path) as pdf:
                total_pages = min(len(pdf.pages), MAX_PAGES)
                result["num_pages"] = total_pages
                
                # Извлекаем метаданные
                if pdf.metadata:
                    result["metadata"] = dict(pdf.metadata)
                
                # Извлекаем текст по страницам
                text_chunks = []
                for page_num in tqdm(range(total_pages), desc="Parsing PDF"):
                    page = pdf.pages[page_num]
                    page_text = page.extract_text() or ""
                    self.pages_text.append(page_text)
                    text_chunks.append(page_text)
                    
                    # Извлекаем таблицы
                    tables = page.extract_tables()
                    if tables:
                        for table in tables:
                            result["tables"].append({
                                "page": page_num + 1,
                                "data": table
                            })
                
                # Объединяем текст
                result["full_text"] = "\n\n".join(text_chunks)
                
                # Разбиваем на чанки для LLM
                result["chunks"] = self._chunk_text(result["full_text"])
                
        except Exception as e:
            print(f"Error parsing PDF: {e}")
            # Fallback на PyPDF2
            result["full_text"] = self._parse_with_pypdf2()
            result["chunks"] = self._chunk_text(result["full_text"])
        
        return result
    
    def _parse_with_pypdf2(self) -> str:
        """Резервный метод парсинга через PyPDF2"""
        try:
            with open(self.file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = []
                for page_num in range(min(len(reader.pages), MAX_PAGES)):
                    page = reader.pages[page_num]
                    text.append(page.extract_text())
                return "\n\n".join(text)
        except Exception as e:
            print(f"PyPDF2 parsing failed: {e}")
            return ""
    
    def _chunk_text(self, text: str) -> List[str]:
        """Разбивает текст на перекрывающиеся чанки"""
        if not text:
            return []
        
        # Очищаем текст
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = min(start + CHUNK_SIZE, text_length)
            
            # Стараемся разбить по границе предложения
            if end < text_length:
                # Ищем последнюю точку, вопросительный или восклицательный знак
                last_period = max(
                    text.rfind('. ', start, end),
                    text.rfind('? ', start, end),
                    text.rfind('! ', start, end)
                )
                if last_period != -1:
                    end = last_period + 1
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Двигаемся с перекрытием
            start = max(start + 1, end - OVERLAP_SIZE)
        
        return chunks
    
    def extract_abstract(self) -> Optional[str]:
        """Пытается извлечь аннотацию из текста"""
        if not self.full_text:
            return None
        
        # Ищем паттерны для аннотации
        patterns = [
            r'Abstract[:\s]+(.*?)(?=\n\n|\n[A-Z]|\Z)',
            r'ABSTRACT[:\s]+(.*?)(?=\n\n|\n[A-Z]|\Z)',
            r'Summary[:\s]+(.*?)(?=\n\n|\Z)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, self.full_text, re.DOTALL | re.IGNORECASE)
            if match:
                abstract = match.group(1).strip()
                if len(abstract) > 100:  # Минимальная длина аннотации
                    return abstract
        
        # Если не нашли, берем первый параграф
        first_para = self.full_text.split('\n\n')[0]
        if len(first_para) > 200:
            return first_para
        
        return None

def extract_metadata_from_text(text: str) -> Dict:
    """Извлекает метаданные из текста (авторы, даты и т.д.)"""
    metadata = {}
    
    # Ищем авторов
    author_patterns = [
        r'Authors?[:\s]+(.*?)(?=\n\n|\n[A-Z]|\Z)',
        r'By[:\s]+(.*?)(?=\n\n|\Z)',
        r'^(.*?)(?=\n\s*\n)'  # Первая строка
    ]
    
    for pattern in author_patterns:
        match = re.search(pattern, text[:500], re.IGNORECASE)  # Ищем в первых 500 символах
        if match:
            authors = match.group(1).strip()
            if len(authors) < 200:
                metadata['authors'] = [a.strip() for a in authors.split(',')]
                break
    
    # Ищем дату
    date_patterns = [
        r'(?:Published|Date)[:\s]+(\d{4})',
        r'(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}'
    ]
    
    for pattern in date_patterns:
        match = re.search(pattern, text[:1000], re.IGNORECASE)
        if match:
            metadata['date'] = match.group(0)
            break
    
    return metadata