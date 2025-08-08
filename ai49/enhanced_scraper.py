import requests
from bs4 import BeautifulSoup
import json
import time
import re
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

@dataclass
class Course:
    name: str
    type: str = "unknown"  # mandatory/elective
    credits: int = 0
    description: str = ""
    prerequisites: List[str] = None
    skills: List[str] = None
    
    def __post_init__(self):
        if self.prerequisites is None:
            self.prerequisites = []
        if self.skills is None:
            self.skills = []

@dataclass
class ProgramMetadata:
    name: str
    institute: str = ""
    duration: str = ""
    language: str = ""
    cost: int = 0
    form: str = ""
    dormitory: bool = False
    military_center: bool = False
    accredited: bool = False

@dataclass
class CareerPath:
    title: str
    description: str = ""
    skills_required: List[str] = None
    related_courses: List[str] = None
    
    def __post_init__(self):
        if self.skills_required is None:
            self.skills_required = []
        if self.related_courses is None:
            self.related_courses = []

@dataclass
class ProgramInfo:
    url: str
    metadata: ProgramMetadata
    courses: List[Course] = None
    career_paths: List[CareerPath] = None
    admission_requirements: List[str] = None
    exam_dates: List[str] = None
    
    def __post_init__(self):
        if self.courses is None:
            self.courses = []
        if self.career_paths is None:
            self.career_paths = []
        if self.admission_requirements is None:
            self.admission_requirements = []
        if self.exam_dates is None:
            self.exam_dates = []

class ITMOScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def get_page_content(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch and parse webpage content"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def extract_program_metadata(self, soup: BeautifulSoup) -> ProgramMetadata:
        """Extract program metadata from the page"""
        # Extract program title
        title_elem = soup.find('h1') or soup.find('title')
        program_name = title_elem.get_text(strip=True) if title_elem else "Unknown Program"
        
        # Clean up the title
        if 'ИТМО' in program_name:
            program_name = program_name.replace('ИТМО', '').strip()
        
        metadata = ProgramMetadata(name=program_name)
        
        # Extract metadata from info cards/blocks
        info_blocks = soup.find_all(['div', 'section'], class_=re.compile(r'info|card|block|meta'))
        
        for block in info_blocks:
            text = block.get_text(strip=True).lower()
            
            # Extract duration
            if 'год' in text and not metadata.duration:
                duration_match = re.search(r'(\d+)\s*год', text)
                if duration_match:
                    metadata.duration = f"{duration_match.group(1)} года"
            
            # Extract cost
            if '₽' in text or 'рубл' in text:
                cost_match = re.search(r'(\d+(?:\s*\d+)*)\s*(?:₽|рубл)', text.replace(' ', ''))
                if cost_match:
                    cost_str = cost_match.group(1).replace(' ', '')
                    try:
                        metadata.cost = int(cost_str)
                    except ValueError:
                        pass
            
            # Extract language
            if 'русский' in text:
                metadata.language = "Русский"
            elif 'english' in text or 'английский' in text:
                metadata.language = "Английский"
            
            # Extract form of study
            if 'очная' in text:
                metadata.form = "Очная"
            elif 'заочная' in text:
                metadata.form = "Заочная"
            
            # Extract boolean flags
            if 'общежитие' in text and 'да' in text:
                metadata.dormitory = True
            if 'военный' in text and 'да' in text:
                metadata.military_center = True
            if 'аккредитация' in text and 'да' in text:
                metadata.accredited = True
        
        # Extract institute information
        institute_elem = soup.find(text=re.compile(r'институт', re.I))
        if institute_elem:
            # Find parent element that contains the full institute name
            parent = institute_elem.parent
            if parent:
                institute_text = parent.get_text(strip=True)
                if 'институт' in institute_text.lower():
                    metadata.institute = institute_text
        
        return metadata
    
    def extract_courses(self, soup: BeautifulSoup) -> List[Course]:
        """Extract course information from the page"""
        courses = []
        
        # Look for curriculum sections with various possible selectors
        curriculum_selectors = [
            'div[class*="curriculum"]',
            'div[class*="course"]',
            'div[class*="subject"]',
            'div[class*="discipline"]',
            'section[class*="curriculum"]',
            'ul[class*="course"]',
            'li[class*="course"]'
        ]
        
        for selector in curriculum_selectors:
            elements = soup.select(selector)
            for elem in elements:
                # Extract course names from various elements
                course_elements = elem.find_all(['li', 'div', 'span', 'p'], string=re.compile(r'.+'))
                
                for course_elem in course_elements:
                    course_text = course_elem.get_text(strip=True)
                    
                    # Filter out non-course content
                    if (len(course_text) > 10 and 
                        not re.match(r'^\d+$', course_text) and
                        'курс' not in course_text.lower() and
                        'семестр' not in course_text.lower()):
                        
                        # Determine course type
                        course_type = "mandatory"
                        if any(word in course_text.lower() for word in ['выборн', 'электив', 'optional']):
                            course_type = "elective"
                        
                        # Extract credits if present
                        credits = 0
                        credit_match = re.search(r'(\d+)\s*(?:кредит|зет|ects)', course_text.lower())
                        if credit_match:
                            credits = int(credit_match.group(1))
                        
                        course = Course(
                            name=course_text,
                            type=course_type,
                            credits=credits
                        )
                        
                        # Avoid duplicates
                        if not any(c.name == course.name for c in courses):
                            courses.append(course)
        
        return courses
    
    def extract_career_paths(self, soup: BeautifulSoup) -> List[CareerPath]:
        """Extract career path information"""
        career_paths = []
        
        # Look for career-related sections
        career_selectors = [
            'div[class*="career"]',
            'div[class*="job"]',
            'div[class*="profession"]',
            'section[class*="career"]'
        ]
        
        for selector in career_selectors:
            elements = soup.select(selector)
            for elem in elements:
                # Extract career titles and descriptions
                career_items = elem.find_all(['h3', 'h4', 'div', 'li'])
                
                for item in career_items:
                    text = item.get_text(strip=True)
                    if len(text) > 5 and len(text) < 200:  # Reasonable length for career titles
                        career_path = CareerPath(title=text)
                        
                        # Look for description in next sibling or child elements
                        description_elem = item.find_next_sibling(['p', 'div'])
                        if description_elem:
                            career_path.description = description_elem.get_text(strip=True)
                        
                        career_paths.append(career_path)
        
        return career_paths
    
    def extract_admission_info(self, soup: BeautifulSoup) -> tuple[List[str], List[str]]:
        """Extract admission requirements and exam dates"""
        requirements = []
        exam_dates = []
        
        # Look for admission-related sections
        admission_text = soup.get_text()
        
        # Extract exam dates
        date_pattern = r'(\d{1,2}\.\d{1,2}\.\d{4})'
        dates = re.findall(date_pattern, admission_text)
        exam_dates.extend(dates)
        
        # Look for requirements sections
        req_sections = soup.find_all(text=re.compile(r'требования|документы|поступление', re.I))
        for section in req_sections:
            parent = section.parent
            if parent:
                req_text = parent.get_text(strip=True)
                if len(req_text) > 20:
                    requirements.append(req_text)
        
        return requirements, exam_dates
    
    def scrape_program(self, url: str) -> Optional[ProgramInfo]:
        """Scrape complete program information"""
        print(f"Scraping program: {url}")
        
        soup = self.get_page_content(url)
        if not soup:
            return None
        
        # Extract all components
        metadata = self.extract_program_metadata(soup)
        courses = self.extract_courses(soup)
        career_paths = self.extract_career_paths(soup)
        requirements, exam_dates = self.extract_admission_info(soup)
        
        program_info = ProgramInfo(
            url=url,
            metadata=metadata,
            courses=courses,
            career_paths=career_paths,
            admission_requirements=requirements,
            exam_dates=exam_dates
        )
        
        print(f"Extracted: {len(courses)} courses, {len(career_paths)} career paths")
        return program_info
    
    def scrape_itmo_programs(self) -> Dict[str, ProgramInfo]:
        """Scrape both ITMO AI programs"""
        programs = {}
        
        urls = {
            'ai': 'https://abit.itmo.ru/program/master/ai',
            'ai_product': 'https://abit.itmo.ru/program/master/ai_product'
        }
        
        for program_key, url in urls.items():
            program_info = self.scrape_program(url)
            if program_info:
                programs[program_key] = program_info
            
            # Be respectful to the server
            time.sleep(2)
        
        return programs
    
    def save_programs_data(self, programs: Dict[str, ProgramInfo], filename: str = 'itmo_programs.json'):
        """Save scraped data to JSON file"""
        # Convert dataclasses to dictionaries
        programs_dict = {}
        for key, program in programs.items():
            programs_dict[key] = asdict(program)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(programs_dict, f, ensure_ascii=False, indent=2)
        
        print(f"Data saved to {filename}")

def main():
    """Main function to test the scraper"""
    scraper = ITMOScraper()
    
    # Scrape both programs
    programs = scraper.scrape_itmo_programs()
    
    # Display results
    for program_name, program_info in programs.items():
        print(f"\n=== {program_name.upper()} PROGRAM ===")
        print(f"Name: {program_info.metadata.name}")
        print(f"Institute: {program_info.metadata.institute}")
        print(f"Duration: {program_info.metadata.duration}")
        print(f"Cost: {program_info.metadata.cost} ₽")
        print(f"Language: {program_info.metadata.language}")
        print(f"Courses found: {len(program_info.courses)}")
        
        # Show first few courses
        for i, course in enumerate(program_info.courses[:5]):
            print(f"  {i+1}. {course.name} ({course.type})")
        
        print(f"Career paths: {len(program_info.career_paths)}")
        for career in program_info.career_paths[:3]:
            print(f"  - {career.title}")
    
    # Save to file
    scraper.save_programs_data(programs)

if __name__ == "__main__":
    main()