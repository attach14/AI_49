# ITMO Chatbot Technical Specification

## 1. Web Scraping Implementation Details

### 1.1 ITMO Website Analysis

Based on the browser inspection of ITMO pages, we need to identify the correct HTML structure for data extraction.

#### Target Data Points for Each Program:

**Program Metadata:**
- Program name and title
- Institute/Department
- Duration (2 years)
- Language (Russian)
- Cost (599,000 ₽)
- Form of study (Full-time)
- Dormitory availability
- Military training center availability
- State accreditation status

**Curriculum Data:**
- Course names by semester
- Course types (mandatory/elective)
- Credit hours
- Course descriptions
- Prerequisites
- Skills and competencies gained

**Additional Information:**
- Career paths and job prospects
- Admission requirements
- Entrance exam dates
- Faculty information
- Program manager contacts

### 1.2 Enhanced Scraping Strategy

```python
# Proposed scraping approach
class ITMOProgramScraper:
    def __init__(self):
        self.ai_url = "https://abit.itmo.ru/program/master/ai"
        self.ai_product_url = "https://abit.itmo.ru/program/master/ai_product"
    
    def extract_program_data(self, url):
        # Extract all program information
        return {
            'metadata': self.extract_metadata(soup),
            'curriculum': self.extract_curriculum(soup),
            'career_info': self.extract_career_info(soup),
            'admission_info': self.extract_admission_info(soup),
            'faculty_info': self.extract_faculty_info(soup)
        }
```

**Key CSS Selectors to Investigate:**
- Program title: Look for main heading elements
- Metadata boxes: The purple information cards visible on the page
- Curriculum sections: May be in expandable sections or separate pages
- Career information: Usually in dedicated sections
- Faculty contacts: Contact information sections

### 1.3 Data Validation and Quality Assurance

- Verify extracted data completeness
- Cross-reference with official ITMO documentation
- Implement data freshness checks
- Handle missing or malformed data gracefully

## 2. Data Models and Storage

### 2.1 JSON Schema Design

```json
{
  "programs": {
    "ai": {
      "metadata": {
        "name": "Искусственный интеллект",
        "institute": "Институт прикладных компьютерных наук",
        "duration": "2 года",
        "language": "Русский",
        "cost": 599000,
        "form": "Очная",
        "dormitory": true,
        "military_center": true,
        "accredited": true
      },
      "curriculum": {
        "semester_1": [
          {
            "name": "Course Name",
            "type": "mandatory|elective",
            "credits": 6,
            "description": "Course description",
            "prerequisites": ["prerequisite1", "prerequisite2"],
            "skills": ["skill1", "skill2"]
          }
        ]
      },
      "career_paths": [
        {
          "title": "Data Scientist",
          "description": "Career description",
          "skills_required": ["Python", "ML", "Statistics"],
          "related_courses": ["course1", "course2"]
        }
      ],
      "admission": {
        "requirements": ["Bachelor's degree", "English proficiency"],
        "exam_dates": ["2025-08-12", "2025-08-14"],
        "documents_required": ["diploma", "transcript"]
      },
      "faculty": {
        "program_manager": {
          "name": "Name",
          "email": "email@itmo.ru",
          "phone": "+7 (999) 526-79-88"
        }
      }
    },
    "ai_product": {
      // Similar structure for AI Product program
    }
  }
}
```

### 2.2 Data Access Layer

```python
class ProgramDataManager:
    def __init__(self, data_file='itmo_programs.json'):
        self.data = self.load_data(data_file)
    
    def get_program_info(self, program_name):
        return self.data['programs'].get(program_name)
    
    def compare_programs(self, criteria):
        # Return comparison between AI and AI Product
        pass
    
    def find_courses_by_skill(self, skill):
        # Find courses that teach specific skills
        pass
    
    def get_career_paths(self, program_name=None):
        # Get career information
        pass
```

## 3. Natural Language Processing Implementation

### 3.1 Question Classification System

**Question Categories:**
1. **Program Comparison**: "What's the difference between AI and AI Product?"
2. **Course Information**: "What courses are in the AI program?"
3. **Career Questions**: "What jobs can I get after AI program?"
4. **Admission Questions**: "When are the entrance exams?"
5. **Recommendation Requests**: "Which program is better for me?"
6. **Specific Course**: "Tell me about Machine Learning course"

### 3.2 NLP Pipeline Implementation

```python
class QuestionProcessor:
    def __init__(self):
        self.question_patterns = {
            'comparison': [
                r'разниц[аы].*между',
                r'сравни.*программ',
                r'что лучше.*или',
                r'отличи[ея].*от'
            ],
            'course_info': [
                r'какие.*курс[ыи]',
                r'предмет[ыи].*программ',
                r'что изучают.*в',
                r'дисциплин[ыи]'
            ],
            'career': [
                r'работ[аы].*после',
                r'карьер[аы]',
                r'професси[ия]',
                r'трудоустройство'
            ]
        }
    
    def classify_question(self, question):
        # Classify question type using regex patterns
        pass
    
    def extract_entities(self, question):
        # Extract program names, course names, skills
        pass
```

### 3.3 Response Generation Strategy

**Template-Based Responses:**
- Structured program comparisons
- Course listings with descriptions
- Career path information
- Admission requirements

**Dynamic Content:**
- Personalized recommendations based on user background
- Filtered course lists based on interests
- Customized comparison criteria

### 3.4 Relevance Filtering

```python
class RelevanceFilter:
    def __init__(self):
        self.itmo_keywords = ['итмо', 'itmo', 'ии', 'ai', 'искусственный интеллект']
        self.program_keywords = ['магистратура', 'программа', 'курс', 'обучение']
    
    def is_relevant_question(self, question):
        # Check if question is about ITMO AI programs
        return self.contains_itmo_context(question) and \
               self.contains_program_context(question)
```

## 4. Enhanced Telegram Bot Implementation

### 4.1 Bot Architecture

```python
class ITMOChatBot:
    def __init__(self, token):
        self.bot = Bot(token=token)
        self.dp = Dispatcher()
        self.data_manager = ProgramDataManager()
        self.nlp_processor = QuestionProcessor()
        self.relevance_filter = RelevanceFilter()
        
    async def setup_handlers(self):
        # Command handlers
        self.dp.message(Command("start"))(self.start_handler)
        self.dp.message(Command("compare"))(self.compare_handler)
        self.dp.message(Command("recommend"))(self.recommend_handler)
        
        # Message handlers
        self.dp.message()(self.process_question)
```

### 4.2 Conversation Flow Design

**User Journey:**
1. **Welcome** (`/start`): Introduction to bot capabilities
2. **Background Collection**: Ask about user's experience and interests
3. **Question Processing**: Handle specific questions
4. **Recommendations**: Provide personalized advice
5. **Follow-up**: Suggest related questions or actions

### 4.3 Response Formatting

**Message Types:**
- **Text responses**: For simple questions
- **Structured comparisons**: Tables or lists
- **Course recommendations**: Formatted lists with descriptions
- **Quick replies**: Suggested follow-up questions

```python
class ResponseFormatter:
    def format_program_comparison(self, comparison_data):
        # Create formatted comparison message
        pass
    
    def format_course_list(self, courses, program_name):
        # Format course information
        pass
    
    def format_career_info(self, career_paths):
        # Format career information
        pass
```

## 5. Recommendation System

### 5.1 User Background Analysis

**Background Categories:**
- **Technical Experience**: Programming languages, frameworks
- **Academic Background**: Previous degree, specialization
- **Career Goals**: Desired job roles, industries
- **Interests**: Specific AI areas (ML, NLP, Computer Vision, etc.)

### 5.2 Recommendation Algorithm

```python
class RecommendationEngine:
    def __init__(self, data_manager):
        self.data_manager = data_manager
        self.skill_course_mapping = self.build_skill_mapping()
    
    def recommend_program(self, user_background):
        # Analyze user background and recommend AI vs AI Product
        ai_score = self.calculate_program_fit('ai', user_background)
        ai_product_score = self.calculate_program_fit('ai_product', user_background)
        
        return self.generate_recommendation(ai_score, ai_product_score)
    
    def recommend_electives(self, program, user_interests):
        # Recommend elective courses based on interests
        pass
```

### 5.3 Recommendation Criteria

**For Program Selection:**
- **AI Program**: More theoretical, research-oriented
- **AI Product Program**: More practical, product-oriented

**For Course Selection:**
- Match user's technical background
- Align with career goals
- Consider prerequisite requirements
- Balance theoretical and practical courses

## 6. Quality Assurance and Testing

### 6.1 Test Scenarios

**Functional Tests:**
1. Program comparison requests
2. Course information queries
3. Career path questions
4. Admission requirement questions
5. Recommendation requests
6. Irrelevant question filtering

**Edge Cases:**
1. Malformed questions
2. Mixed language input (Russian/English)
3. Very long questions
4. Questions about other universities
5. Technical jargon and abbreviations

### 6.2 Performance Metrics

**Response Quality:**
- Accuracy of information provided
- Relevance to user question
- Completeness of response

**User Experience:**
- Response time (<3 seconds)
- Conversation flow smoothness
- Help and guidance effectiveness

## 7. Deployment and Maintenance

### 7.1 Deployment Strategy

1. **Development Environment**: Local testing with test bot token
2. **Staging Environment**: Limited user testing
3. **Production Environment**: Full deployment with monitoring

### 7.2 Monitoring and Updates

**Data Freshness:**
- Regular scraping of ITMO pages
- Validation of extracted data
- Update notifications for significant changes

**Bot Performance:**
- Response time monitoring
- Error rate tracking
- User satisfaction feedback

### 7.3 Maintenance Tasks

**Regular Updates:**
- Program information updates
- New course additions
- Career path information updates
- Bot response improvements

**Technical Maintenance:**
- Dependency updates
- Security patches
- Performance optimizations
- Bug fixes

This technical specification provides a comprehensive roadmap for implementing the ITMO AI programs chatbot with all required functionality.