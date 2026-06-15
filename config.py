# config.py
import os
from pathlib import Path

# Пути
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"
SUMMARIES_DIR = OUTPUT_DIR / "summaries"
PDF_DIR = BASE_DIR / "pdfs"

# Создаем директории
for dir_path in [OUTPUT_DIR, SUMMARIES_DIR, PDF_DIR]:
    dir_path.mkdir(exist_ok=True)

# Настройки Llama
LLAMA_MODEL = "llama3:latest"  # или "llama3:8b", "llama3:70b"
LLAMA_TEMPERATURE = 0.3
LLAMA_NUM_PREDICT = 2048

# Настройки PDF
MAX_PAGES = 50  # Максимум страниц для парсинга
CHUNK_SIZE = 2000  # Размер чанка для LLM (символов)
OVERLAP_SIZE = 200  # Перекрытие между чанками

# Структура JSON для вывода
JSON_SCHEMA = {
    "title": "string",
    "authors": ["string"],
    "abstract": "string",
    "publication_date": "string",
    "keywords": ["string"],
    "sections": [
        {
            "title": "string",
            "summary": "string",
            "key_points": ["string"]
        }
    ],
    "methodology": {
        "approach": "string",
        "techniques": ["string"],
        "sample_size": "string",
        "timeframe": "string"
    },
    "results": {
        "main_findings": ["string"],
        "statistics": {},
        "performance_metrics": {}
    },
    "conclusions": ["string"],
    "limitations": ["string"],
    "future_work": ["string"],
    "references_count": "integer"
}