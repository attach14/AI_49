# ITMO AI Programs Chatbot Architecture

## Project Overview

This document outlines the architecture for developing an intelligent chatbot that helps prospective students choose between ITMO University's two master's programs:
- **AI Program**: https://abit.itmo.ru/program/master/ai
- **AI Product Program**: https://abit.itmo.ru/program/master/ai_product

## Current State Analysis

### Existing Implementation
- **Basic web scraping**: `ai_49.py` and `ai49/bot.py` contain initial scraping logic
- **Telegram bot foundation**: Basic bot structure with aiogram library
- **Limited functionality**: Currently only collects program URLs from users

### Issues with Current Implementation
1. **Ineffective scraping**: Current scraping looks for `curriculum-block-content` class which may not exist or capture complete data
2. **No data structure**: Scraped data is just printed as text without structured storage
3. **No NLP capabilities**: Bot cannot understand or answer specific questions
4. **No program comparison**: Cannot help users compare the two programs
5. **No recommendation system**: Cannot suggest courses based on user background

## Proposed Architecture

### 1. Data Layer

#### 1.1 Web Scraping Enhancement
```
Enhanced Scraper Module
├── ITMO Page Parser
│   ├── Program metadata extraction
│   ├── Course list extraction
│   ├── Prerequisites parsing
│   ├── Career paths extraction
│   └── Faculty information
├── Data Validation
└── Structured Data Storage
```

**Key improvements needed:**
- Analyze actual HTML structure of ITMO pages
- Extract comprehensive program information:
  - Program overview and objectives
  - Complete course curriculum by semesters
  - Course descriptions and prerequisites
  - Elective course options
  - Career paths and job prospects
  - Faculty information
  - Admission requirements
  - Program duration and structure

#### 1.2 Data Models
```python
# Proposed data structures
ProgramInfo:
  - name: str
  - url: str
  - overview: str
  - duration: str
  - language: str
  - cost: int
  - admission_requirements: List[str]
  - career_paths: List[str]
  - semesters: List[Semester]

Semester:
  - number: int
  - courses: List[Course]

Course:
  - name: str
  - type: str (mandatory/elective)
  - credits: int
  - description: str
  - prerequisites: List[str]
  - skills_gained: List[str]
```

### 2. Knowledge Base Layer

#### 2.1 Program Knowledge Base
- Structured storage of both AI and AI Product program data
- Course relationships and dependencies
- Skills mapping between courses
- Career path correlations

#### 2.2 Question-Answer Mapping
- Common questions about programs
- Comparison criteria (courses, career paths, difficulty)
- Recommendation logic based on user background

### 3. Natural Language Processing Layer

#### 3.1 Question Understanding
```
NLP Pipeline
├── Question Classification
│   ├── Program comparison questions
│   ├── Course-specific questions
│   ├── Career path questions
│   ├── Admission questions
│   └── Recommendation requests
├── Entity Extraction
│   ├── Course names
│   ├── Skills/technologies
│   ├── Career interests
│   └── User background
└── Intent Recognition
```

#### 3.2 Response Generation
- Template-based responses for structured data
- Dynamic comparison generation
- Personalized recommendations
- Relevance filtering (only ITMO AI/AI Product topics)

### 4. Application Layer

#### 4.1 Enhanced Telegram Bot
```
Bot Architecture
├── Command Handlers
│   ├── /start - Welcome and program introduction
│   ├── /compare - Direct program comparison
│   ├── /recommend - Course recommendations
│   └── /help - Available commands
├── Conversation Flow
│   ├── User background collection
│   ├── Question processing
│   ├── Context maintenance
│   └── Follow-up suggestions
└── Response Formatting
    ├── Text responses
    ├── Structured comparisons
    └── Course lists
```

#### 4.2 Core Features
1. **Program Comparison**: Side-by-side comparison of AI vs AI Product
2. **Course Recommendations**: Based on user background and interests
3. **Q&A System**: Answer specific questions about programs
4. **Relevance Filtering**: Only respond to ITMO AI/AI Product related queries
5. **User Context**: Remember user preferences within conversation

## Implementation Strategy

### Phase 1: Enhanced Data Extraction
1. **Analyze ITMO website structure**
   - Inspect HTML elements for both program pages
   - Identify all relevant data sections
   - Map CSS selectors for reliable extraction

2. **Implement robust scraping**
   - Extract program metadata
   - Parse course curricula
   - Collect course descriptions
   - Gather career information

3. **Create structured data storage**
   - Design JSON/database schema
   - Implement data validation
   - Create data access layer

### Phase 2: Knowledge Base Development
1. **Build program knowledge base**
   - Structure extracted data
   - Create course relationships
   - Map skills to courses

2. **Develop comparison logic**
   - Define comparison criteria
   - Create difference highlighting
   - Build recommendation algorithms

### Phase 3: NLP Integration
1. **Question classification system**
   - Identify question types
   - Extract relevant entities
   - Determine user intent

2. **Response generation**
   - Template-based responses
   - Dynamic content insertion
   - Relevance validation

### Phase 4: Bot Enhancement
1. **Improve conversation flow**
   - Better user onboarding
   - Context-aware responses
   - Follow-up suggestions

2. **Add advanced features**
   - Course recommendations
   - Program comparison
   - Background-based advice

## Technical Stack

### Core Technologies
- **Python 3.8+**: Main programming language
- **aiogram**: Telegram bot framework
- **BeautifulSoup/Scrapy**: Web scraping
- **requests**: HTTP client
- **JSON**: Data storage format

### NLP Options
- **Local approach**: sentence-transformers, spaCy, NLTK
- **API approach**: OpenAI GPT, Google Cloud NLP
- **Hybrid approach**: Local for basic processing, API for complex queries

### Data Storage
- **JSON files**: Simple structured storage
- **SQLite**: Relational data if needed
- **In-memory**: For session data

## Success Criteria

### Functional Requirements
1. ✅ Extract comprehensive data from both ITMO programs
2. ✅ Answer specific questions about courses and career paths
3. ✅ Compare AI vs AI Product programs effectively
4. ✅ Provide personalized course recommendations
5. ✅ Only respond to relevant ITMO program questions
6. ✅ Maintain conversation context

### Quality Requirements
1. **Accuracy**: >90% correct responses for program-related questions
2. **Relevance**: Reject non-ITMO questions appropriately
3. **Completeness**: Cover all major aspects of both programs
4. **Usability**: Intuitive conversation flow
5. **Performance**: Response time <3 seconds

## Risk Mitigation

### Technical Risks
1. **Website structure changes**: Regular monitoring and scraping updates
2. **Rate limiting**: Implement respectful scraping with delays
3. **Data quality**: Validation and manual verification
4. **Bot reliability**: Error handling and fallback responses

### User Experience Risks
1. **Irrelevant questions**: Clear scope communication
2. **Complex queries**: Graceful degradation to simpler responses
3. **User confusion**: Clear help and examples

## Next Steps

1. **Immediate**: Analyze current ITMO website structure
2. **Short-term**: Implement enhanced scraping and data models
3. **Medium-term**: Develop NLP capabilities and bot enhancements
4. **Long-term**: Testing, optimization, and documentation

This architecture provides a solid foundation for creating an intelligent, helpful chatbot that specifically serves prospective ITMO AI program students.