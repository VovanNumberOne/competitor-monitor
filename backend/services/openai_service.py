"""
Сервис для работы с ProxyAPI (OpenAI-совместимый API)
https://proxyapi.ru/docs/openai-text-generation
"""
import base64
import json
import re
import time
import logging
from typing import Optional

from openai import OpenAI

from backend.config import settings
from backend.models.schemas import TextAnalysis, WebsiteAnalysis, ImageAnalysis

# Логгер для сервиса
logger = logging.getLogger("competitor_monitor.openai")


class OpenAIService:
    """Сервис для анализа через ProxyAPI"""
    
    def __init__(self):
        logger.info("=" * 50)
        logger.info("Инициализация OpenAI сервиса")
        logger.info(f"  Модель текста: {settings.openai_model}")
        logger.info(f"  Модель vision: {settings.openai_vision_model}")
        logger.info(f"  API ключ: {'*' * 10}...{settings.proxy_api_key[-4:] if settings.proxy_api_key else 'НЕ ЗАДАН'}")
        
        # ProxyAPI - OpenAI-совместимый API для России
        self.client = OpenAI(
            api_key=settings.proxy_api_key
        )
        self.model = settings.openai_model
        self.vision_model = settings.openai_vision_model
        
        logger.info("OpenAI сервис инициализирован успешно ✓")
        logger.info("=" * 50)
    
    def _parse_json_response(self, content: str) -> dict:
        """Извлечь JSON из ответа модели"""
        logger.debug(f"Парсинг JSON ответа, длина: {len(content)} символов")
        
        # Пробуем найти JSON в markdown блоке
        json_match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', content)
        if json_match:
            content = json_match.group(1)
            logger.debug("JSON найден в markdown блоке")
        
        # Пробуем найти JSON объект
        json_match = re.search(r'\{[\s\S]*\}', content)
        if json_match:
            content = json_match.group(0)
            logger.debug("JSON объект извлечён")
        
        try:
            result = json.loads(content)
            logger.debug(f"JSON успешно распарсен, ключей: {len(result)}")
            return result
        except json.JSONDecodeError as e:
            logger.warning(f"Ошибка парсинга JSON: {e}")
            logger.debug(f"Проблемный контент: {content[:200]}...")
            return {}
    
    async def analyze_text(self, text: str) -> TextAnalysis:
        """Анализ текста конкурента"""
        logger.info("=" * 50)
        logger.info("📝 АНАЛИЗ ТЕКСТА КОНКУРЕНТА")
        logger.info(f"  Длина текста: {len(text)} символов")
        logger.info(f"  Превью: {text[:100]}...")
        logger.info(f"  Модель: {self.model}")
        
        system_prompt = system_prompt = """Ты — эксперт по конкурентному анализу в нише электронной техники и пригона автомобилей. 
Проанализируй предоставленный текст конкурента (описание товара, услуги, УТП) и верни структурированный JSON-ответ.

Формат ответа (строго JSON):
{
  "strengths": ["сильная сторона 1", "сильная сторона 2", ...],
  "weaknesses": ["слабая сторона 1", "слабая сторона 2", ...],
  "unique_offers": ["уникальное предложение 1", "уникальное предложение 2", ...],
  "recommendations": ["рекомендация 1", "рекомендация 2", ...],
  "summary": "Краткое резюме анализа",
  "content_quality_score": 7.5,
  "persuasiveness_score": 8.0,
  "clarity_score": 8.5,
  "seo_score": 6.5
}

Критерии оценки (0-10):
- content_quality_score: полнота информации, детализация характеристик, наличие технических данных
- persuasiveness_score: убедительность текста, наличие выгод для клиента, работа с возражениями
- clarity_score: понятность, структура, читаемость, отсутствие "воды"
- seo_score: наличие ключевых слов, оптимизация под поисковые запросы

Особое внимание для ниши:
- Пригон авто: прозрачность условий, этапы работы, калькуляторы стоимости, гарантии
- Техника: полнота характеристик, сравнение моделей, наличие в продаже
- Сервис (ремонт, trade-in): понятность условий, прозрачность цен, сроки

Важно:
- Каждый массив должен содержать 3-5 пунктов
- Пиши на русском языке
- Будь конкретен и практичен
- Оценки ставь обоснованно"""

        start_time = time.time()
        logger.info("  Отправка запроса к API...")
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Проанализируй текст конкурента:\n\n{text}"}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            elapsed = time.time() - start_time
            logger.info(f"  ✓ Ответ получен за {elapsed:.2f} сек")
            
            content = response.choices[0].message.content
            logger.info(f"  Длина ответа: {len(content)} символов")
            logger.debug(f"  Использовано токенов: {response.usage.total_tokens if response.usage else 'N/A'}")
            
            data = self._parse_json_response(content)
            
            result = TextAnalysis(
                strengths=data.get("strengths", []),
                weaknesses=data.get("weaknesses", []),
                unique_offers=data.get("unique_offers", []),
                recommendations=data.get("recommendations", []),
                summary=data.get("summary", ""),
                content_quality_score=data.get("content_quality_score"),
                persuasiveness_score=data.get("persuasiveness_score"),
                clarity_score=data.get("clarity_score"),
                seo_score=data.get("seo_score")
            )
            
            logger.info(f"  Результат: {len(result.strengths)} сильных, {len(result.weaknesses)} слабых сторон")
            logger.info("=" * 50)
            
            return result
            
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"  ✗ Ошибка API за {elapsed:.2f} сек: {e}")
            logger.error("=" * 50)
            raise
    
    async def analyze_image(self, image_base64: str, mime_type: str = "image/jpeg") -> ImageAnalysis:
        """Анализ изображения (баннер, сайт, упаковка)"""
        logger.info("=" * 50)
        logger.info("🖼️ АНАЛИЗ ИЗОБРАЖЕНИЯ")
        logger.info(f"  Размер base64: {len(image_base64)} символов")
        logger.info(f"  MIME тип: {mime_type}")
        logger.info(f"  Модель: {self.vision_model}")
        
        system_prompt = system_prompt = """Ты — эксперт по визуальному маркетингу и дизайну в нише электронной техники и автомобилей. 
Проанализируй изображение конкурента (баннер, карточка товара, скриншот сайта) и верни структурированный JSON-ответ.

Формат ответа (строго JSON):
{
  "description": "Детальное описание того, что изображено",
  "marketing_insights": ["инсайт 1", "инсайт 2", ...],
  "visual_style_score": 7,
  "visual_style_analysis": "Анализ визуального стиля конкурента",
  "recommendations": ["рекомендация 1", "рекомендация 2", ...],
  "design_score": 7.5,
  "animation_potential": 6.0,
  "product_presentation": 8.0,
  "color_harmony": 8.5,
  "typography_quality": 7.0
}

Критерии оценки (0-10):
- design_score: общий визуальный стиль, современность, чистота дизайна
- animation_potential: потенциал для анимации (3D-обзоры товара, hover-эффекты, видео-обзоры, параллакс)
- product_presentation: качество подачи товара (фото, ракурсы, детализация, инфографика)
- color_harmony: гармония цветов, соответствие нише (техника/авто)
- typography_quality: качество типографики, читаемость, иерархия заголовков

Особое внимание для ниши:
- Техника: качество фото товара, показ деталей, сравнение моделей
- Авто: презентация автомобилей, фото интерьера/экстерьера, атмосфера
- Баннеры: заметность акций, читаемость текста, призыв к действию
- Навигация: удобство меню, видность кнопок "Купить"/"Подробнее"

Важно:
- Все score поля — числа от 0 до 10 (можно с десятичной частью)
- Каждый массив должен содержать 3-5 пунктов
- Пиши на русском языке
- Оценивай: цветовую палитру, типографику, композицию, UX/UI элементы"""

        start_time = time.time()
        logger.info("  Отправка запроса к Vision API...")
        
        try:
            response = self.client.chat.completions.create(
                model=self.vision_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Проанализируй это изображение конкурента с точки зрения маркетинга и дизайна:"
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:{mime_type};base64,{image_base64}"
                                }
                            }
                        ]
                    }
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            elapsed = time.time() - start_time
            logger.info(f"  ✓ Ответ получен за {elapsed:.2f} сек")
            
            content = response.choices[0].message.content
            logger.info(f"  Длина ответа: {len(content)} символов")
            
            data = self._parse_json_response(content)
            
            result = ImageAnalysis(
                description=data.get("description", ""),
                marketing_insights=data.get("marketing_insights", []),
                visual_style_score=data.get("visual_style_score", 5),
                visual_style_analysis=data.get("visual_style_analysis", ""),
                recommendations=data.get("recommendations", []),
                design_score=data.get("design_score"),
                animation_potential=data.get("animation_potential"),
                product_presentation=data.get("product_presentation"),
                color_harmony=data.get("color_harmony"),
                typography_quality=data.get("typography_quality")
            )
            
            logger.info(f"  Результат: оценка стиля {result.visual_style_score}/10")
            logger.info(f"  Инсайтов: {len(result.marketing_insights)}, рекомендаций: {len(result.recommendations)}")
            logger.info("=" * 50)
            
            return result
            
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"  ✗ Ошибка Vision API за {elapsed:.2f} сек: {e}")
            logger.error("=" * 50)
            raise
    
    async def analyze_parsed_content(
        self, 
        title: Optional[str], 
        h1: Optional[str], 
        paragraph: Optional[str]
    ) -> WebsiteAnalysis:
        """Анализ распарсенного контента сайта"""
        logger.info("📄 Анализ распарсенного контента")
        logger.info(f"  Title: {title[:50] if title else 'N/A'}...")
        logger.info(f"  H1: {h1[:50] if h1 else 'N/A'}...")
        logger.info(f"  Абзац: {paragraph[:50] if paragraph else 'N/A'}...")
        
        content_parts = []
        if title:
            content_parts.append(f"Заголовок страницы (title): {title}")
        if h1:
            content_parts.append(f"Главный заголовок (H1): {h1}")
        if paragraph:
            content_parts.append(f"Первый абзац: {paragraph}")
        
        combined_text = "\n\n".join(content_parts)
        
        if not combined_text.strip():
            logger.warning("  ⚠ Контент пустой, возвращаем пустой анализ")
            return WebsiteAnalysis(
                summary="Не удалось извлечь контент для анализа"
            )
        
        return await self.analyze_text(combined_text)
    
    async def analyze_website_screenshot(
        self,
        screenshot_base64: str,
        url: str,
        title: Optional[str] = None,
        h1: Optional[str] = None,
        first_paragraph: Optional[str] = None
    ) -> WebsiteAnalysis:
        """Комплексный анализ сайта конкурента по скриншоту"""
        logger.info("=" * 50)
        logger.info("🌐 КОМПЛЕКСНЫЙ АНАЛИЗ САЙТА")
        logger.info(f"  URL: {url}")
        logger.info(f"  Title: {title[:50] if title else 'N/A'}...")
        logger.info(f"  H1: {h1[:50] if h1 else 'N/A'}...")
        logger.info(f"  Размер скриншота: {len(screenshot_base64)} символов base64")
        logger.info(f"  Модель: {self.vision_model}")
        
        # Формируем контекст из извлечённых данных
        context_parts = [f"URL сайта: {url}"]
        if title:
            context_parts.append(f"Title страницы: {title}")
        if h1:
            context_parts.append(f"Главный заголовок (H1): {h1}")
        if first_paragraph:
            context_parts.append(f"Текст на странице: {first_paragraph[:300]}")
        
        context = "\n".join(context_parts)
        logger.debug(f"  Контекст:\n{context}")
        
        system_prompt = system_prompt = """Ты — эксперт по конкурентному анализу и UX/UI дизайну в нише электронной техники и пригона автомобилей. 
Проанализируй скриншот сайта конкурента и верни структурированный JSON-ответ.

Формат ответа (строго JSON):
{
  "strengths": ["сильная сторона 1", "сильная сторона 2", ...],
  "weaknesses": ["слабая сторона 1", "слабая сторона 2", ...],
  "unique_offers": ["уникальное предложение/фича 1", "уникальное предложение/фича 2", ...],
  "recommendations": ["рекомендация 1", "рекомендация 2", ...],
  "summary": "Комплексное резюме анализа сайта конкурента",
  "design_score": 7.5,
  "animation_potential": 6.0,
  "catalog_usability": 8.0,
  "trust_signals": 7.0,
  "conversion_elements": 8.5,
  "niche_fit": 9.0
}

Критерии оценки (0-10):
- design_score: визуальный стиль, современность, чистота, соответствие нише
- animation_potential: потенциал для анимации (3D-обзоры товаров, hover-эффекты, видео, параллакс, интерактивные конфигураторы)
- catalog_usability: удобство каталога, фильтров, поиска, сортировки, навигации
- trust_signals: гарантии, отзывы, сертификаты, прозрачность условий пригона/ремонта
- conversion_elements: CTA-кнопки, конфигуратор ПК, калькулятор trade-in, акции, баннеры
- niche_fit: насколько сайт хорошо решает задачи покупателя техники и авто

При анализе обращай внимание на:
1. Дизайн и визуальный стиль (цвета, шрифты, композиция)
2. UX/UI: навигация (Каталог/Авто/Акции/Trade-in/Ремонт), расположение элементов
3. Контент: заголовки, тексты, призывы к действию
4. Уникальные предложения: пригон из Китая/Кореи/Японии, сборка ПК под заказ
5. Целевая аудитория: кто покупатель (частники, бизнес, геймеры?)
6. Технологичность: конфигураторы, калькуляторы, онлайн-запись
7. Мульти-нишевость: как совмещены техника и авто (не путает ли это пользователя?)

Важно:
- Все score поля — числа от 0 до 10 (можно с десятичной частью)
- Каждый массив должен содержать 4-6 конкретных пунктов
- Пиши на русском языке
- Будь конкретен и практичен
- Давай actionable рекомендации
- Оценки ставь обоснованно, с кратким пояснением в summary"""

        start_time = time.time()
        logger.info("  Отправка скриншота в Vision API...")
        
        try:
            response = self.client.chat.completions.create(
                model=self.vision_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": f"Проведи комплексный конкурентный анализ этого сайта:\n\n{context}"
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{screenshot_base64}"
                                }
                            }
                        ]
                    }
                ],
                temperature=0.7,
                max_tokens=3000
            )
            
            elapsed = time.time() - start_time
            logger.info(f"  ✓ Ответ получен за {elapsed:.2f} сек")
            
            content = response.choices[0].message.content
            logger.info(f"  Длина ответа: {len(content)} символов")
            
            data = self._parse_json_response(content)
            
            result = WebsiteAnalysis(
                strengths=data.get("strengths", []),
                weaknesses=data.get("weaknesses", []),
                unique_offers=data.get("unique_offers", []),
                recommendations=data.get("recommendations", []),
                summary=data.get("summary", ""),
                design_score=data.get("design_score"),
                animation_potential=data.get("animation_potential"),
                catalog_usability=data.get("catalog_usability"),
                trust_signals=data.get("trust_signals"),
                conversion_elements=data.get("conversion_elements"),
                niche_fit=data.get("niche_fit")
            )
            
            logger.info(f"  Результат:")
            logger.info(f"    - Сильных сторон: {len(result.strengths)}")
            logger.info(f"    - Слабых сторон: {len(result.weaknesses)}")
            logger.info(f"    - УТП: {len(result.unique_offers)}")
            logger.info(f"    - Рекомендаций: {len(result.recommendations)}")
            logger.info(f"  Резюме: {result.summary[:100]}...")
            logger.info("=" * 50)
            
            return result
            
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"  ✗ Ошибка Vision API за {elapsed:.2f} сек: {e}")
            logger.error("=" * 50)
            raise


# Глобальный экземпляр
logger.info("Создание глобального экземпляра OpenAI сервиса...")
openai_service = OpenAIService()
