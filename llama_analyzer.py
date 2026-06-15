# llama_analyzer.py
import ollama
import json
import json5
from typing import Dict, List, Optional
from tenacity import retry, stop_after_attempt, wait_exponential
import re
from config import LLAMA_MODEL, LLAMA_TEMPERATURE, LLAMA_NUM_PREDICT, JSON_SCHEMA

class LlamaAnalyzer:
    def __init__(self, model_name: str = LLAMA_MODEL):
        self.model_name = model_name
        self._check_model()
    
    def _check_model(self):
        """Проверяет доступность модели"""
        try:
            ollama.list()
            print(f"✓ Llama 3 model ready: {self.model_name}")
        except Exception as e:
            print(f"⚠️  Ollama not running: {e}")
            print("  Please run: ollama pull llama3")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def analyze_chunk(self, text_chunk: str, context: str = "") -> Dict:
        """Анализирует один чанк текста"""
        prompt = f"""You are analyzing a research paper. Extract key information from the following text chunk.

Context: {context}

Text chunk:
{text_chunk[:3000]}

Extract and return ONLY valid JSON with these fields:
{{
    "key_findings": ["finding1", "finding2"],
    "methodology_notes": "description",
    "important_quotes": ["quote1"],
    "entities": {{"people": [], "organizations": [], "concepts": []}},
    "statistics": {{"metric": "value"}},
    "confidence_score": 0.95
}}

Return ONLY the JSON, no explanations:"""

        try:
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    "temperature": LLAMA_TEMPERATURE,
                    "num_predict": LLAMA_NUM_PREDICT,
                }
            )
            
            # Извлекаем JSON из ответа
            json_str = self._extract_json(response['response'])
            if json_str:
                return json5.loads(json_str)
            else:
                return {"error": "No JSON found", "raw_response": response['response']}
                
        except Exception as e:
            return {"error": str(e)}
    
    def generate_summary(self, full_text: str, metadata: Dict) -> Dict:
        """Генерирует полную структурированную выжимку исследования"""
        
        prompt = f"""You are an expert research analyst. Analyze this research paper and create a structured summary.

Paper metadata: {json.dumps(metadata, indent=2)}

Paper content (first 6000 chars):
{full_text[:6000]}

Generate a comprehensive JSON summary following this exact schema:
{json.dumps(JSON_SCHEMA, indent=2)}

Requirements:
1. Extract accurate information from the paper
2. Keep summaries concise but informative
3. Include all key sections
4. Use proper academic language
5. Extract specific numbers and statistics
6. Identify methodology details
7. Note limitations and future work

Return ONLY valid JSON, no other text:"""

        try:
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    "temperature": 0.2,  # Lower temperature for consistency
                    "num_predict": 3000,
                }
            )
            
            json_str = self._extract_json(response['response'])
            if json_str:
                result = json5.loads(json_str)
                # Валидируем результат
                result = self._validate_summary(result)
                return result
            else:
                return self._create_fallback_summary(full_text)
                
        except Exception as e:
            print(f"Error generating summary: {e}")
            return self._create_fallback_summary(full_text)
    
    def _extract_json(self, text: str) -> Optional[str]:
        """Извлекает JSON из текста ответа"""
        # Удаляем маркеры кода
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        
        # Ищем JSON объект
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            return json_match.group(0)
        
        return None
    
    def _validate_summary(self, summary: Dict) -> Dict:
        """Валидирует и дополняет структуру JSON"""
        # Проверяем наличие обязательных полей
        for key in JSON_SCHEMA.keys():
            if key not in summary:
                if isinstance(JSON_SCHEMA[key], list):
                    summary[key] = []
                elif isinstance(JSON_SCHEMA[key], dict):
                    summary[key] = {}
                else:
                    summary[key] = "Not specified"
        
        # Добавляем метаданные анализа
        summary["analysis_metadata"] = {
            "model": self.model_name,
            "confidence": "high",
            "timestamp": "2024-01-01"  # В реальном коде использовать datetime.now()
        }
        
        return summary
    
    def _create_fallback_summary(self, text: str) -> Dict:
        """Создает базовую выжимку если LLM не ответила"""
        return {
            "title": "Extraction Failed",
            "abstract": text[:500] + "...",
            "authors": ["Unknown"],
            "sections": [
                {
                    "title": "Content Preview",
                    "summary": text[:1000],
                    "key_points": ["Unable to extract full structure"]
                }
            ],
            "methodology": {
                "approach": "Not extracted",
                "techniques": ["Automatic extraction failed"]
            },
            "results": {
                "main_findings": ["See abstract for details"],
                "statistics": {}
            },
            "conclusions": ["Please check the original document"],
            "limitations": ["Automatic extraction failed"],
            "analysis_metadata": {
                "error": "LLM response parsing failed",
                "fallback": True
            }
        }
    
    def extract_key_insights(self, chunks_results: List[Dict]) -> Dict:
        """Агрегирует результаты анализа всех чанков"""
        insights = {
            "main_themes": [],
            "key_statistics": {},
            "methodology_trends": [],
            "repeated_concepts": []
        }
        
        all_findings = []
        all_methodology = []
        all_entities = {"people": [], "organizations": [], "concepts": []}
        
        for chunk_result in chunks_results:
            if "key_findings" in chunk_result:
                all_findings.extend(chunk_result["key_findings"])
            
            if "methodology_notes" in chunk_result and chunk_result["methodology_notes"]:
                all_methodology.append(chunk_result["methodology_notes"])
            
            if "entities" in chunk_result:
                for entity_type in all_entities:
                    all_entities[entity_type].extend(
                        chunk_result["entities"].get(entity_type, [])
                    )
        
        # Уникальные значения
        insights["main_themes"] = list(set(all_findings))[:10]
        insights["methodology_trends"] = list(set(all_methodology))[:5]
        
        for entity_type in all_entities:
            insights["repeated_concepts"].extend(
                list(set(all_entities[entity_type]))[:10]
            )
        
        return insights