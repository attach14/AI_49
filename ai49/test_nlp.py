#!/usr/bin/env python3
"""
Test script for ITMO Chatbot NLP functionality
"""

import sys
import json
from nlp_processor import ITMOQuestionProcessor, ResponseGenerator, QuestionType

def test_question_classification():
    """Test question classification functionality"""
    print("🧪 Testing Question Classification")
    print("=" * 50)
    
    processor = ITMOQuestionProcessor()
    
    test_cases = [
        ("Какая разница между программами AI и AI Product в ИТМО?", QuestionType.PROGRAM_COMPARISON),
        ("Какие курсы изучают в программе искусственного интеллекта?", QuestionType.COURSE_INFO),
        ("Где можно работать после окончания AI программы?", QuestionType.CAREER_PATHS),
        ("Как поступить на магистратуру по ИИ в ИТМО?", QuestionType.ADMISSION_INFO),
        ("Что лучше выбрать для карьеры в ML?", QuestionType.RECOMMENDATION),
        ("Расскажи о курсе машинного обучения", QuestionType.SPECIFIC_COURSE),
        ("Расскажи о погоде в Москве", QuestionType.UNKNOWN),
    ]
    
    correct = 0
    total = len(test_cases)
    
    for question, expected_type in test_cases:
        analysis = processor.analyze_question(question)
        actual_type = analysis.question_type
        
        status = "✅" if actual_type == expected_type else "❌"
        print(f"{status} {question}")
        print(f"   Ожидалось: {expected_type.value}")
        print(f"   Получено: {actual_type.value}")
        print(f"   Уверенность: {analysis.confidence:.2f}")
        print()
        
        if actual_type == expected_type:
            correct += 1
    
    accuracy = correct / total * 100
    print(f"📊 Точность классификации: {accuracy:.1f}% ({correct}/{total})")
    return accuracy

def test_relevance_filtering():
    """Test relevance filtering"""
    print("\n🔍 Testing Relevance Filtering")
    print("=" * 50)
    
    processor = ITMOQuestionProcessor()
    
    relevant_questions = [
        "Какие курсы в программе AI ИТМО?",
        "Сравни программы искусственного интеллекта",
        "Магистратура по ИИ в университете ИТМО",
        "AI Product программа обучения"
    ]
    
    irrelevant_questions = [
        "Какая погода в Санкт-Петербурге?",
        "Как приготовить борщ?",
        "Курс доллара сегодня",
        "Программы в МГУ"
    ]
    
    print("Релевантные вопросы:")
    for question in relevant_questions:
        is_relevant = processor.is_relevant_question(question)
        status = "✅" if is_relevant else "❌"
        print(f"{status} {question}")
    
    print("\nНерелевантные вопросы:")
    for question in irrelevant_questions:
        is_relevant = processor.is_relevant_question(question)
        status = "❌" if is_relevant else "✅"
        print(f"{status} {question}")

def test_entity_extraction():
    """Test entity extraction"""
    print("\n🎯 Testing Entity Extraction")
    print("=" * 50)
    
    processor = ITMOQuestionProcessor()
    
    test_questions = [
        "Сравни программы AI и AI Product в ИТМО",
        "Какие курсы машинного обучения в программе искусственного интеллекта?",
        "Изучают ли Python и TensorFlow в AI программе?",
        "Карьера в области computer vision после ИТМО"
    ]
    
    for question in test_questions:
        analysis = processor.analyze_question(question)
        print(f"❓ {question}")
        print(f"   Программы: {analysis.programs_mentioned}")
        print(f"   Курсы: {analysis.courses_mentioned}")
        print(f"   Навыки: {analysis.skills_mentioned}")
        print()

def test_response_generation():
    """Test response generation"""
    print("\n💬 Testing Response Generation")
    print("=" * 50)
    
    processor = ITMOQuestionProcessor()
    generator = ResponseGenerator()
    
    # Create sample data for testing
    sample_data = {
        "ai": {
            "metadata": {
                "name": "Искусственный интеллект",
                "duration": "2 года",
                "cost": 599000,
                "language": "Русский"
            },
            "courses": [
                {"name": "Машинное обучение", "type": "mandatory", "credits": 6},
                {"name": "Нейронные сети", "type": "mandatory", "credits": 6},
                {"name": "Компьютерное зрение", "type": "elective", "credits": 4}
            ]
        },
        "ai_product": {
            "metadata": {
                "name": "AI Product",
                "duration": "2 года", 
                "cost": 599000,
                "language": "Русский"
            },
            "courses": [
                {"name": "Продуктовая аналитика", "type": "mandatory", "credits": 6},
                {"name": "ML в продуктах", "type": "mandatory", "credits": 6},
                {"name": "A/B тестирование", "type": "elective", "credits": 4}
            ]
        }
    }
    
    generator.programs_data = sample_data
    
    test_questions = [
        "Сравни программы AI и AI Product",
        "Какие курсы в программе AI?",
        "Где можно работать после AI программы?",
        "Как поступить в ИТМО?",
        "Что выбрать для карьеры в ML?",
        "Расскажи о погоде"
    ]
    
    for question in test_questions:
        analysis = processor.analyze_question(question)
        response = generator.generate_response(analysis)
        
        print(f"❓ {question}")
        print(f"📝 Ответ:\n{response}")
        print("-" * 30)

def main():
    """Run all tests"""
    print("🤖 ITMO Chatbot NLP Testing Suite")
    print("=" * 60)
    
    try:
        # Run all tests
        accuracy = test_question_classification()
        test_relevance_filtering()
        test_entity_extraction()
        test_response_generation()
        
        print("\n" + "=" * 60)
        print("✅ Все тесты завершены!")
        print(f"📊 Общая точность классификации: {accuracy:.1f}%")
        
        if accuracy >= 80:
            print("🎉 Система готова к использованию!")
        else:
            print("⚠️  Требуется доработка классификации вопросов")
            
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()