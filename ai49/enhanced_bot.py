import logging
import asyncio
import json
from typing import Dict, Optional
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

# Import our custom modules
from nlp_processor import ITMOQuestionProcessor, ResponseGenerator, QuestionType
from enhanced_scraper import ITMOScraper

# Bot configuration
API_TOKEN = '8322756414:AAGIjDyhXv5eyvVqA7MCevGROWFRZH4bMvg'

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ITMOChatBot:
    def __init__(self, token: str):
        self.bot = Bot(token=token)
        self.dp = Dispatcher()
        
        # Initialize NLP components
        self.nlp_processor = ITMOQuestionProcessor()
        self.response_generator = ResponseGenerator()
        
        # User session storage
        self.user_sessions: Dict[int, Dict] = {}
        
        # Setup handlers
        self.setup_handlers()
        
        # Try to load existing program data
        self.load_program_data()
    
    def load_program_data(self):
        """Load program data from JSON file"""
        try:
            self.response_generator.load_programs_data('itmo_programs.json')
            logger.info("Program data loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load program data: {e}")
    
    def setup_handlers(self):
        """Setup bot message handlers"""
        self.dp.message(Command("start"))(self.start_handler)
        self.dp.message(Command("help"))(self.help_handler)
        self.dp.message(Command("compare"))(self.compare_handler)
        self.dp.message(Command("courses"))(self.courses_handler)
        self.dp.message(Command("career"))(self.career_handler)
        self.dp.message(Command("admission"))(self.admission_handler)
        self.dp.message(Command("recommend"))(self.recommend_handler)
        self.dp.message(Command("update_data"))(self.update_data_handler)
        
        # General message handler
        self.dp.message()(self.process_message)
        
        # Callback query handler for inline keyboards
        self.dp.callback_query()(self.process_callback)
    
    def create_main_menu(self) -> InlineKeyboardMarkup:
        """Create main menu with quick action buttons"""
        builder = InlineKeyboardBuilder()
        
        builder.row(
            InlineKeyboardButton(text="🔍 Сравнить программы", callback_data="compare"),
            InlineKeyboardButton(text="📚 Курсы", callback_data="courses")
        )
        builder.row(
            InlineKeyboardButton(text="💼 Карьера", callback_data="career"),
            InlineKeyboardButton(text="📝 Поступление", callback_data="admission")
        )
        builder.row(
            InlineKeyboardButton(text="🎯 Рекомендации", callback_data="recommend"),
            InlineKeyboardButton(text="❓ Помощь", callback_data="help")
        )
        
        return builder.as_markup()
    
    async def start_handler(self, message: types.Message):
        """Handle /start command"""
        user_id = message.from_user.id
        user_name = message.from_user.first_name or "друг"
        
        # Initialize user session
        self.user_sessions[user_id] = {
            'started': True,
            'background': {},
            'preferences': {}
        }
        
        welcome_text = f"""
🎓 **Добро пожаловать, {user_name}!**

Я помогу вам выбрать между двумя магистерскими программами ИТМО:
• **Искусственный интеллект** (AI)
• **AI Product** (продуктовый ИИ)

🤖 **Что я умею:**
• Сравнивать программы
• Рассказывать о курсах и учебных планах
• Объяснять карьерные возможности
• Помогать с поступлением
• Давать персональные рекомендации

💬 **Как пользоваться:**
Просто задайте вопрос или используйте кнопки ниже!

Например: "Какая разница между программами AI и AI Product?"
        """
        
        await message.answer(
            welcome_text,
            reply_markup=self.create_main_menu(),
            parse_mode="Markdown"
        )
    
    async def help_handler(self, message: types.Message):
        """Handle /help command"""
        help_text = """
🆘 **Справка по боту**

**📝 Команды:**
• `/start` - Начать работу с ботом
• `/compare` - Сравнить программы AI и AI Product
• `/courses` - Узнать о курсах в программах
• `/career` - Карьерные возможности
• `/admission` - Информация о поступлении
• `/recommend` - Получить рекомендации
• `/help` - Показать эту справку

**💬 Примеры вопросов:**
• "Чем отличается AI от AI Product?"
• "Какие курсы в программе искусственного интеллекта?"
• "Где можно работать после AI программы?"
• "Как поступить на магистратуру по ИИ?"
• "Что лучше выбрать для карьеры в ML?"

**⚠️ Важно:**
Я отвечаю только на вопросы о магистерских программах ИТМО по искусственному интеллекту.
        """
        
        await message.answer(help_text, parse_mode="Markdown")
    
    async def compare_handler(self, message: types.Message):
        """Handle /compare command"""
        analysis = self.nlp_processor.analyze_question("сравни программы AI и AI Product")
        response = self.response_generator.generate_program_comparison(analysis)
        await message.answer(response, parse_mode="Markdown")
    
    async def courses_handler(self, message: types.Message):
        """Handle /courses command"""
        analysis = self.nlp_processor.analyze_question("какие курсы в программах")
        response = self.response_generator.generate_course_info(analysis)
        await message.answer(response, parse_mode="Markdown")
    
    async def career_handler(self, message: types.Message):
        """Handle /career command"""
        analysis = self.nlp_processor.analyze_question("карьерные возможности")
        response = self.response_generator.generate_career_info(analysis)
        await message.answer(response, parse_mode="Markdown")
    
    async def admission_handler(self, message: types.Message):
        """Handle /admission command"""
        analysis = self.nlp_processor.analyze_question("как поступить")
        response = self.response_generator.generate_admission_info(analysis)
        await message.answer(response, parse_mode="Markdown")
    
    async def recommend_handler(self, message: types.Message):
        """Handle /recommend command"""
        user_id = message.from_user.id
        
        # Start recommendation flow
        recommend_text = """
🎯 **Персональные рекомендации**

Чтобы дать вам лучший совет, расскажите о себе:

**🎓 Ваше образование:**
• Какая у вас специальность?
• Есть ли опыт программирования?

**💼 Карьерные цели:**
• Где хотите работать?
• Какая роль вас интересует?

**🤖 Интересы в ИИ:**
• Что вас больше привлекает - теория или практика?
• Какие области ИИ интересны?

Просто опишите это в свободной форме!
        """
        
        # Mark user as in recommendation flow
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {}
        self.user_sessions[user_id]['in_recommendation'] = True
        
        await message.answer(recommend_text, parse_mode="Markdown")
    
    async def update_data_handler(self, message: types.Message):
        """Handle /update_data command - scrape fresh data"""
        await message.answer("🔄 Обновляю данные о программах...")
        
        try:
            scraper = ITMOScraper()
            programs = scraper.scrape_itmo_programs()
            
            if programs:
                scraper.save_programs_data(programs)
                self.response_generator.load_programs_data()
                await message.answer("✅ Данные успешно обновлены!")
            else:
                await message.answer("❌ Не удалось получить данные с сайта ИТМО")
        except Exception as e:
            logger.error(f"Error updating data: {e}")
            await message.answer("❌ Ошибка при обновлении данных")
    
    async def process_message(self, message: types.Message):
        """Process general messages"""
        user_id = message.from_user.id
        question = message.text
        
        # Check if user is in recommendation flow
        if (user_id in self.user_sessions and 
            self.user_sessions[user_id].get('in_recommendation')):
            await self.process_recommendation_input(message)
            return
        
        # Analyze the question
        analysis = self.nlp_processor.analyze_question(question)
        
        # Log the analysis
        logger.info(f"Question: {question}")
        logger.info(f"Type: {analysis.question_type.value}, Confidence: {analysis.confidence}")
        
        # Generate and send response
        response = self.response_generator.generate_response(analysis)
        
        # Add quick action buttons for relevant responses
        reply_markup = None
        if analysis.question_type in [QuestionType.PROGRAM_COMPARISON, QuestionType.GENERAL_INFO]:
            reply_markup = self.create_main_menu()
        
        await message.answer(response, reply_markup=reply_markup, parse_mode="Markdown")
    
    async def process_recommendation_input(self, message: types.Message):
        """Process user input for recommendations"""
        user_id = message.from_user.id
        user_input = message.text.lower()
        
        # Simple analysis of user background
        recommendation = "🎯 **Персональная рекомендация:**\n\n"
        
        # Analyze user interests
        if any(word in user_input for word in ['теория', 'исследования', 'наука', 'phd']):
            recommendation += "✅ **Рекомендую AI программу**, потому что:\n"
            recommendation += "• Больше теоретических курсов\n"
            recommendation += "• Фокус на исследованиях\n"
            recommendation += "• Подготовка к научной карьере\n"
        elif any(word in user_input for word in ['продукт', 'бизнес', 'практика', 'стартап']):
            recommendation += "✅ **Рекомендую AI Product программу**, потому что:\n"
            recommendation += "• Больше практических навыков\n"
            recommendation += "• Фокус на продуктовой разработке\n"
            recommendation += "• Подготовка к работе в IT-компаниях\n"
        else:
            recommendation += "🤔 **Обе программы могут подойти!**\n\n"
            recommendation += "**AI программа** - если интересны исследования\n"
            recommendation += "**AI Product** - если хотите создавать продукты\n"
        
        recommendation += "\n💡 **Совет**: Изучите учебные планы обеих программ!"
        
        # Reset recommendation flow
        self.user_sessions[user_id]['in_recommendation'] = False
        
        await message.answer(recommendation, reply_markup=self.create_main_menu(), parse_mode="Markdown")
    
    async def process_callback(self, callback_query: types.CallbackQuery):
        """Process inline keyboard callbacks"""
        data = callback_query.data
        
        # Map callback data to handlers
        callback_handlers = {
            'compare': self.compare_handler,
            'courses': self.courses_handler,
            'career': self.career_handler,
            'admission': self.admission_handler,
            'recommend': self.recommend_handler,
            'help': self.help_handler
        }
        
        if data in callback_handlers:
            # Create a fake message object for the handler
            fake_message = types.Message(
                message_id=0,
                from_user=callback_query.from_user,
                date=callback_query.message.date,
                chat=callback_query.message.chat,
                content_type="text",
                options={}
            )
            
            await callback_handlers[data](fake_message)
        
        # Answer the callback query
        await callback_query.answer()
    
    async def start_polling(self):
        """Start the bot"""
        logger.info("Starting ITMO AI Programs Bot...")
        await self.dp.start_polling(self.bot)

async def main():
    """Main function"""
    bot = ITMOChatBot(API_TOKEN)
    
    try:
        await bot.start_polling()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot error: {e}")
    finally:
        await bot.bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())