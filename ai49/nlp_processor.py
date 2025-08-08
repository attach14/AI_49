import re
import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class QuestionType(Enum):
    PROGRAM_COMPARISON = "comparison"
    COURSE_INFO = "course_info"
    CAREER_PATHS = "career"
    ADMISSION_INFO = "admission"
    RECOMMENDATION = "recommendation"
    SPECIFIC_COURSE = "specific_course"
    GENERAL_INFO = "general"
    UNKNOWN = "unknown"

@dataclass
class QuestionAnalysis:
    question_type: QuestionType
    entities: Dict[str, List[str]]
    confidence: float
    programs_mentioned: List[str]
    courses_mentioned: List[str]
    skills_mentioned: List[str]

class ITMOQuestionProcessor:
    def __init__(self):
        # Russian language patterns for question classification
        self.question_patterns = {
            QuestionType.PROGRAM_COMPARISON: [
                r'разниц[аы].*между',
                r'сравни.*программ',
                r'что лучше.*или',
                r'отличи[ея].*от',
                r'чем отличается',
                r'какая программа лучше',
                r'выбрать между',
                r'сравнение программ'
            ],
            QuestionType.COURSE_INFO: [
                r'какие.*курс[ыи]',
                r'предмет[ыи].*программ',
                r'что изучают.*в',
                r'дисциплин[ыи]',
                r'учебный план',
                r'программа обучения',
                r'список курсов'
            ],
            QuestionType.CAREER_PATHS: [
                r'работ[аы].*после',
                r'карьер[аы]',
                r'професси[ия]',
                r'трудоустройство',
                r'где работать',
                r'кем работать',
                r'вакансии',
                r'зарплата'
            ],
            QuestionType.ADMISSION_INFO: [
                r'поступление',
                r'экзамен[ыи]',
                r'документы',
                r'требования',
                r'как поступить',
                r'вступительные',
                r'конкурс',
                r'баллы'
            ],
            QuestionType.RECOMMENDATION: [
                r'что.*выбрать',
                r'посоветуй',
                r'рекомендуй',
                r'подходит.*мне',
                r'лучше.*для.*меня',
                r'стоит.*изучать',
                r'какие.*курсы.*взять'
            ],
            QuestionType.SPECIFIC_COURSE: [
                r'расскажи.*о.*курсе',
                r'что.*за.*предмет',
                r'изучают.*в.*курсе',
                r'сложный.*курс',
                r'машинное обучение',
                r'нейронные сети',
                r'deep learning'
            ]
        }
        
        # ITMO and program-related keywords
        self.itmo_keywords = [
            'итмо', 'itmo', 'университет итмо', 'спбгу итмо'
        ]
        
        self.program_keywords = {
            'ai': ['ии', 'ai', 'искусственный интеллект', 'artificial intelligence'],
            'ai_product': ['ai product', 'ии продукт', 'продуктовый ии', 'продуктовая аналитика']
        }
        
        # Common course names and skills
        self.course_keywords = [
            'машинное обучение', 'machine learning', 'ml',
            'нейронные сети', 'neural networks', 'deep learning',
            'компьютерное зрение', 'computer vision', 'cv',
            'обработка языка', 'nlp', 'natural language processing',
            'анализ данных', 'data analysis', 'data science',
            'алгоритмы', 'algorithms', 'структуры данных',
            'python', 'программирование', 'programming',
            'математика', 'statistics', 'статистика'
        ]
        
        self.skill_keywords = [
            'python', 'r', 'sql', 'tensorflow', 'pytorch',
            'pandas', 'numpy', 'scikit-learn', 'keras',
            'git', 'docker', 'aws', 'azure', 'gcp'
        ]
    
    def is_relevant_question(self, question: str) -> bool:
        """Check if question is relevant to ITMO AI programs"""
        question_lower = question.lower()
        
        # Check for ITMO context
        has_itmo_context = any(keyword in question_lower for keyword in self.itmo_keywords)
        
        # Check for program context
        has_program_context = any(
            keyword in question_lower
            for keywords in self.program_keywords.values()
            for keyword in keywords
        )
        
        # Check for general education context
        education_keywords = [
            'магистратура', 'программа', 'курс', 'обучение', 'учеба',
            'университет', 'институт', 'образование', 'поступление',
            'карьера', 'работа', 'изучают', 'дисциплины', 'предметы'
        ]
        has_education_context = any(keyword in question_lower for keyword in education_keywords)
        
        # Check for AI/ML related keywords
        ai_keywords = [
            'машинное обучение', 'нейронные сети', 'искусственный интеллект',
            'data science', 'анализ данных', 'компьютерное зрение'
        ]
        has_ai_context = any(keyword in question_lower for keyword in ai_keywords)
        
        # Question is relevant if it has:
        # 1. ITMO context, OR
        # 2. (Program context AND education context), OR
        # 3. (AI context AND education context)
        return (has_itmo_context or
                (has_program_context and has_education_context) or
                (has_ai_context and has_education_context))
    
    def classify_question(self, question: str) -> QuestionType:
        """Classify the type of question"""
        question_lower = question.lower()
        
        # Score each question type
        type_scores = {}
        
        for question_type, patterns in self.question_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, question_lower):
                    score += 1
            type_scores[question_type] = score
        
        # Return the type with highest score, or UNKNOWN if no matches
        if max(type_scores.values()) > 0:
            return max(type_scores, key=type_scores.get)
        else:
            return QuestionType.UNKNOWN
    
    def extract_entities(self, question: str) -> Dict[str, List[str]]:
        """Extract entities from the question"""
        question_lower = question.lower()
        entities = {
            'programs': [],
            'courses': [],
            'skills': []
        }
        
        # Extract program mentions
        for program, keywords in self.program_keywords.items():
            for keyword in keywords:
                if keyword in question_lower:
                    entities['programs'].append(program)
        
        # Extract course mentions
        for course in self.course_keywords:
            if course in question_lower:
                entities['courses'].append(course)
        
        # Extract skill mentions
        for skill in self.skill_keywords:
            if skill in question_lower:
                entities['skills'].append(skill)
        
        # Remove duplicates
        for key in entities:
            entities[key] = list(set(entities[key]))
        
        return entities
    
    def analyze_question(self, question: str) -> QuestionAnalysis:
        """Perform complete question analysis"""
        if not self.is_relevant_question(question):
            return QuestionAnalysis(
                question_type=QuestionType.UNKNOWN,
                entities={},
                confidence=0.0,
                programs_mentioned=[],
                courses_mentioned=[],
                skills_mentioned=[]
            )
        
        question_type = self.classify_question(question)
        entities = self.extract_entities(question)
        
        # Calculate confidence based on entity extraction and pattern matching
        confidence = 0.5  # Base confidence for relevant questions
        
        if question_type != QuestionType.UNKNOWN:
            confidence += 0.3
        
        if entities['programs']:
            confidence += 0.1
        
        if entities['courses'] or entities['skills']:
            confidence += 0.1
        
        confidence = min(confidence, 1.0)
        
        return QuestionAnalysis(
            question_type=question_type,
            entities=entities,
            confidence=confidence,
            programs_mentioned=entities['programs'],
            courses_mentioned=entities['courses'],
            skills_mentioned=entities['skills']
        )

class ResponseGenerator:
    def __init__(self, programs_data: Dict = None):
        self.programs_data = programs_data or {}
        
    def load_programs_data(self, filename: str = 'itmo_programs.json'):
        """Load programs data from JSON file"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                self.programs_data = json.load(f)
        except FileNotFoundError:
            print(f"Warning: {filename} not found. Using empty data.")
            self.programs_data = {}
    
    def generate_program_comparison(self, analysis: QuestionAnalysis) -> str:
        """Generate program comparison response"""
        if not self.programs_data:
            return ("Извините, данные о программах пока недоступны. "
                   "Пожалуйста, попробуйте позже.")
        
        ai_program = self.programs_data.get('ai', {})
        ai_product_program = self.programs_data.get('ai_product', {})
        
        response = "🔍 **Сравнение программ ИТМО:**\n\n"
        
        # Compare metadata
        if ai_program.get('metadata') and ai_product_program.get('metadata'):
            ai_meta = ai_program['metadata']
            ai_product_meta = ai_product_program['metadata']
            
            response += "**📊 Основная информация:**\n"
            response += f"• **AI программа**: {ai_meta.get('name', 'Искусственный интеллект')}\n"
            response += f"• **AI Product программа**: {ai_product_meta.get('name', 'AI Product')}\n"
            response += f"• **Длительность**: {ai_meta.get('duration', '2 года')}\n"
            response += f"• **Стоимость**: {ai_meta.get('cost', 599000)} ₽\n\n"
        
        # Compare courses
        ai_courses = len(ai_program.get('courses', []))
        ai_product_courses = len(ai_product_program.get('courses', []))
        
        response += "**📚 Курсы:**\n"
        response += f"• **AI программа**: {ai_courses} курсов\n"
        response += f"• **AI Product программа**: {ai_product_courses} курсов\n\n"
        
        # General differences
        response += "**🎯 Основные различия:**\n"
        response += "• **AI программа** - больше теории и исследований\n"
        response += "• **AI Product программа** - больше практики и продуктовой разработки\n"
        
        return response
    
    def generate_course_info(self, analysis: QuestionAnalysis) -> str:
        """Generate course information response"""
        programs_mentioned = analysis.programs_mentioned
        
        if not programs_mentioned:
            programs_mentioned = ['ai', 'ai_product']  # Show both if none specified
        
        response = "📚 **Курсы в программах ИТМО:**\n\n"
        
        for program in programs_mentioned:
            program_data = self.programs_data.get(program, {})
            courses = program_data.get('courses', [])
            
            program_name = "AI" if program == 'ai' else "AI Product"
            response += f"**{program_name} программа:**\n"
            
            if courses:
                for i, course in enumerate(courses[:10], 1):  # Show first 10 courses
                    course_name = course.get('name', 'Неизвестный курс')
                    course_type = course.get('type', 'unknown')
                    type_emoji = "🔹" if course_type == 'mandatory' else "🔸"
                    response += f"{type_emoji} {course_name}\n"
                
                if len(courses) > 10:
                    response += f"... и еще {len(courses) - 10} курсов\n"
            else:
                response += "Информация о курсах пока недоступна\n"
            
            response += "\n"
        
        return response
    
    def generate_career_info(self, analysis: QuestionAnalysis) -> str:
        """Generate career information response"""
        response = "💼 **Карьерные возможности после ИТМО:**\n\n"
        
        # General career paths for AI programs
        career_paths = [
            "🤖 **Data Scientist** - анализ данных и машинное обучение",
            "🧠 **ML Engineer** - разработка ML-систем",
            "👁️ **Computer Vision Engineer** - компьютерное зрение",
            "💬 **NLP Engineer** - обработка естественного языка",
            "📊 **AI Product Manager** - управление AI-продуктами",
            "🔬 **AI Researcher** - исследования в области ИИ",
            "🏗️ **AI Architect** - архитектура AI-систем"
        ]
        
        for career in career_paths:
            response += f"{career}\n"
        
        response += "\n**💰 Средняя зарплата:** от 150,000 до 400,000+ рублей\n"
        response += "**🏢 Компании:** Яндекс, Сбер, VK, Тинькофф, международные IT-компании"
        
        return response
    
    def generate_admission_info(self, analysis: QuestionAnalysis) -> str:
        """Generate admission information response"""
        response = "📝 **Поступление в ИТМО:**\n\n"
        
        response += "**📋 Требования:**\n"
        response += "• Диплом бакалавра или специалиста\n"
        response += "• Знание английского языка\n"
        response += "• Портфолио проектов (желательно)\n\n"
        
        response += "**📅 Важные даты:**\n"
        response += "• Подача документов: до 20 июля\n"
        response += "• Вступительные экзамены: август\n"
        response += "• Начало обучения: сентябрь\n\n"
        
        response += "**📞 Контакты:**\n"
        response += "• Email: abit@itmo.ru\n"
        response += "• Телефон: +7 (812) 480-0-480\n"
        response += "• Сайт: abit.itmo.ru"
        
        return response
    
    def generate_recommendation(self, analysis: QuestionAnalysis) -> str:
        """Generate personalized recommendation"""
        response = "🎯 **Рекомендации по выбору программы:**\n\n"
        
        response += "**Выберите AI программу, если:**\n"
        response += "• Интересуетесь теорией и исследованиями\n"
        response += "• Хотите заниматься наукой\n"
        response += "• Планируете PhD или академическую карьеру\n\n"
        
        response += "**Выберите AI Product программу, если:**\n"
        response += "• Хотите создавать AI-продукты\n"
        response += "• Интересует бизнес-применение ИИ\n"
        response += "• Планируете работать в продуктовых командах\n\n"
        
        response += "💡 **Совет**: Рассмотрите свой опыт программирования и карьерные цели!"
        
        return response
    
    def generate_response(self, analysis: QuestionAnalysis) -> str:
        """Generate appropriate response based on question analysis"""
        if analysis.question_type == QuestionType.PROGRAM_COMPARISON:
            return self.generate_program_comparison(analysis)
        elif analysis.question_type == QuestionType.COURSE_INFO:
            return self.generate_course_info(analysis)
        elif analysis.question_type == QuestionType.CAREER_PATHS:
            return self.generate_career_info(analysis)
        elif analysis.question_type == QuestionType.ADMISSION_INFO:
            return self.generate_admission_info(analysis)
        elif analysis.question_type == QuestionType.RECOMMENDATION:
            return self.generate_recommendation(analysis)
        elif analysis.question_type == QuestionType.UNKNOWN:
            return ("❌ Извините, я отвечаю только на вопросы о магистерских программах "
                   "ИТМО по искусственному интеллекту.\n\n"
                   "Попробуйте спросить о:\n"
                   "• Сравнении программ AI и AI Product\n"
                   "• Курсах и учебных планах\n"
                   "• Карьерных возможностях\n"
                   "• Поступлении и требованиях")
        else:
            return ("🤔 Интересный вопрос! Я пока изучаю эту тему. "
                   "Попробуйте переформулировать вопрос или спросите о "
                   "сравнении программ, курсах или карьерных возможностях.")

def main():
    """Test the NLP processor"""
    processor = ITMOQuestionProcessor()
    generator = ResponseGenerator()
    
    test_questions = [
        "Какая разница между программами AI и AI Product в ИТМО?",
        "Какие курсы изучают в программе искусственного интеллекта?",
        "Где можно работать после окончания AI программы?",
        "Как поступить на магистратуру по ИИ в ИТМО?",
        "Что лучше выбрать для карьеры в ML?",
        "Расскажи о погоде в Москве"  # Irrelevant question
    ]
    
    for question in test_questions:
        print(f"\n{'='*50}")
        print(f"Вопрос: {question}")
        
        analysis = processor.analyze_question(question)
        print(f"Тип: {analysis.question_type.value}")
        print(f"Релевантность: {analysis.confidence:.2f}")
        print(f"Программы: {analysis.programs_mentioned}")
        
        response = generator.generate_response(analysis)
        print(f"\nОтвет:\n{response}")

if __name__ == "__main__":
    main()