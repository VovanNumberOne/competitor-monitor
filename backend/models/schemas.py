"""
Pydantic схемы для API
"""
from datetime import datetime
from typing import Optional, List, Union
from pydantic import BaseModel, Field

# === Запросы ===

class TextAnalysisRequest(BaseModel):
    """Запрос на анализ текста"""
    text: str = Field(..., min_length=10, description="Текст для анализа")

class ParseDemoRequest(BaseModel):
    """Запрос на парсинг URL"""
    url: str = Field(..., description="URL для парсинга")

# === Ответы ===

class TextAnalysis(BaseModel):
    """Результат текстового анализа"""
    strengths: List[str] = Field(default_factory=list, description="Сильные стороны")
    weaknesses: List[str] = Field(default_factory=list, description="Слабые стороны")
    unique_offers: List[str] = Field(default_factory=list, description="Уникальные предложения")
    recommendations: List[str] = Field(default_factory=list, description="Рекомендации")
    summary: str = Field("", description="Общее резюме")
    
    # Только текстовые метрики
    content_quality_score: Optional[float] = Field(None, ge=0, le=10, description="Качество контента (0-10)")
    persuasiveness_score: Optional[float] = Field(None, ge=0, le=10, description="Убедительность (0-10)")
    clarity_score: Optional[float] = Field(None, ge=0, le=10, description="Ясность текста (0-10)")
    seo_score: Optional[float] = Field(None, ge=0, le=10, description="SEO оптимизация (0-10)")

class WebsiteAnalysis(BaseModel):
    """Результат анализа сайта"""
    strengths: List[str] = Field(default_factory=list, description="Сильные стороны")
    weaknesses: List[str] = Field(default_factory=list, description="Слабые стороны")
    unique_offers: List[str] = Field(default_factory=list, description="Уникальные предложения")
    recommendations: List[str] = Field(default_factory=list, description="Рекомендации")
    summary: str = Field("", description="Общее резюме")
    
    # Только метрики сайта
    design_score: Optional[float] = Field(None, ge=0, le=10, description="Дизайн (0-10)")
    animation_potential: Optional[float] = Field(None, ge=0, le=10, description="Потенциал анимации (0-10)")
    catalog_usability: Optional[float] = Field(None, ge=0, le=10, description="Удобство каталога (0-10)")
    trust_signals: Optional[float] = Field(None, ge=0, le=10, description="Сигналы доверия (0-10)")
    conversion_elements: Optional[float] = Field(None, ge=0, le=10, description="Элементы конверсии (0-10)")
    niche_fit: Optional[float] = Field(None, ge=0, le=10, description="Соответствие нише (0-10)")

class ImageAnalysis(BaseModel):
    """Результат анализа изображения"""
    description: str = Field("", description="Описание изображения")
    marketing_insights: List[str] = Field(default_factory=list, description="Маркетинговые инсайты")
    visual_style_score: int = Field(0, ge=0, le=10, description="Оценка визуального стиля (0-10)")
    visual_style_analysis: str = Field("", description="Анализ визуального стиля")
    recommendations: List[str] = Field(default_factory=list, description="Рекомендации")
    
    # Визуальные метрики
    design_score: Optional[float] = Field(None, ge=0, le=10, description="Дизайн (0-10)")
    animation_potential: Optional[float] = Field(None, ge=0, le=10, description="Потенциал анимации (0-10)")
    product_presentation: Optional[float] = Field(None, ge=0, le=10, description="Подача товара (0-10)")
    color_harmony: Optional[float] = Field(None, ge=0, le=10, description="Гармония цветов (0-10)")
    typography_quality: Optional[float] = Field(None, ge=0, le=10, description="Качество типографики (0-10)")

# Для обратной совместимости
CompetitorAnalysis = Union[TextAnalysis, WebsiteAnalysis]

class ParsedContent(BaseModel):
    """Результат парсинга страницы"""
    url: str
    title: Optional[str] = None
    h1: Optional[str] = None
    first_paragraph: Optional[str] = None
    analysis: Optional[WebsiteAnalysis] = None
    error: Optional[str] = None

class TextAnalysisResponse(BaseModel):
    """Ответ на анализ текста"""
    success: bool
    analysis: Optional[TextAnalysis] = None
    error: Optional[str] = None

class ImageAnalysisResponse(BaseModel):
    """Ответ на анализ изображения"""
    success: bool
    analysis: Optional[ImageAnalysis] = None
    error: Optional[str] = None

class ParseDemoResponse(BaseModel):
    """Ответ на парсинг"""
    success: bool
    data: Optional[ParsedContent] = None
    error: Optional[str] = None

# === История ===

class HistoryItem(BaseModel):
    """Элемент истории"""
    id: str
    timestamp: datetime
    request_type: str  # "text", "image", "parse"
    request_summary: str
    response_summary: str

class HistoryResponse(BaseModel):
    """Ответ со списком истории"""
    items: List[HistoryItem]
    total: int