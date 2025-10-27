import re
import json
from typing import Dict, List, Tuple
import logging

class ResumeAnalyzer:
    def __init__(self, resume_path: str):
        self.resume_path = resume_path
        self.setup_logging()
        
    def setup_logging(self):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def extract_skills(self, text: str) -> List[str]:
        skill_patterns = [
            r'\b(python|java|javascript|typescript|react|angular|vue|node\.?js|express|django|flask|spring|laravel|php|ruby|rails|go|golang|rust|c\+\+|c#|\.net|swift|kotlin|scala|clojure|haskell|erlang|elixir)\b',
            r'\b(html|css|sass|scss|less|bootstrap|tailwind|materialize|bulma|foundation)\b',
            r'\b(sql|mysql|postgresql|mongodb|redis|cassandra|elasticsearch|dynamodb|sqlite|oracle|sql server)\b',
            r'\b(aws|azure|gcp|google cloud|docker|kubernetes|jenkins|gitlab|github|bitbucket|terraform|ansible|chef|puppet)\b',
            r'\b(linux|unix|windows|macos|ubuntu|centos|debian|redhat|fedora)\b',
            r'\b(git|svn|mercurial|perforce|tfs|vss)\b',
            r'\b(rest|graphql|soap|api|microservices|serverless|lambda|functions)\b',
            r'\b(agile|scrum|kanban|waterfall|devops|ci/cd|tdd|bdd|unit testing|integration testing)\b',
            r'\b(machine learning|ml|artificial intelligence|ai|deep learning|neural networks|tensorflow|pytorch|scikit-learn|pandas|numpy|matplotlib|seaborn)\b',
            r'\b(data science|data analysis|statistics|r|jupyter|notebook|tableau|power bi|looker|d3\.js|plotly)\b'
        ]
        
        skills = set()
        for pattern in skill_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            skills.update([match.lower() for match in matches])
            
        return list(skills)
        
    def extract_experience(self, text: str) -> List[Dict]:
        experience_pattern = r'(?P<company>[A-Z][a-zA-Z\s&.,-]+?)\s*[-–—]\s*(?P<position>[A-Z][a-zA-Z\s&.,-]+?)\s*[-–—]\s*(?P<duration>[A-Za-z0-9\s,–-]+?)(?=\n|$)'
        
        experiences = []
        matches = re.finditer(experience_pattern, text, re.MULTILINE)
        
        for match in matches:
            experiences.append({
                'company': match.group('company').strip(),
                'position': match.group('position').strip(),
                'duration': match.group('duration').strip()
            })
            
        return experiences
        
    def extract_education(self, text: str) -> List[Dict]:
        education_patterns = [
            r'(?P<degree>[A-Z][a-zA-Z\s]+(?:Bachelor|Master|PhD|B\.S\.|M\.S\.|Ph\.D\.|B\.A\.|M\.A\.|Associate|Certificate|Diploma)[a-zA-Z\s]*)\s*[-–—]\s*(?P<school>[A-Z][a-zA-Z\s&.,-]+?)\s*[-–—]\s*(?P<year>\d{4})',
            r'(?P<school>[A-Z][a-zA-Z\s&.,-]+?)\s*[-–—]\s*(?P<degree>[A-Z][a-zA-Z\s]+(?:Bachelor|Master|PhD|B\.S\.|M\.S\.|Ph\.D\.|B\.A\.|M\.A\.|Associate|Certificate|Diploma)[a-zA-Z\s]*)\s*[-–—]\s*(?P<year>\d{4})'
        ]
        
        education = []
        for pattern in education_patterns:
            matches = re.finditer(pattern, text, re.MULTILINE)
            for match in matches:
                education.append({
                    'degree': match.group('degree').strip(),
                    'school': match.group('school').strip(),
                    'year': match.group('year').strip()
                })
                
        return education
        
    def calculate_experience_years(self, experiences: List[Dict]) -> int:
        total_years = 0
        for exp in experiences:
            duration = exp.get('duration', '')
            year_matches = re.findall(r'(\d+)\s*year', duration, re.IGNORECASE)
            if year_matches:
                total_years += sum(int(year) for year in year_matches)
            elif re.search(r'present|current|now', duration, re.IGNORECASE):
                total_years += 1
                
        return total_years
        
    def analyze_resume(self) -> Dict:
        try:
            with open(self.resume_path, 'r', encoding='utf-8') as file:
                text = file.read()
        except Exception as e:
            self.logger.error(f"Error reading resume file: {str(e)}")
            return {}
            
        skills = self.extract_skills(text)
        experiences = self.extract_experience(text)
        education = self.extract_education(text)
        total_experience = self.calculate_experience_years(experiences)
        
        if total_experience < 2:
            experience_level = "entry"
        elif total_experience < 5:
            experience_level = "mid"
        else:
            experience_level = "senior"
            
        skill_categories = {
            'programming_languages': [],
            'frameworks': [],
            'databases': [],
            'cloud_platforms': [],
            'tools': [],
            'methodologies': [],
            'ai_ml': [],
            'data_science': []
        }
        
        for skill in skills:
            if any(lang in skill for lang in ['python', 'java', 'javascript', 'typescript', 'go', 'rust', 'c++', 'c#', 'swift', 'kotlin']):
                skill_categories['programming_languages'].append(skill)
            elif any(fw in skill for fw in ['react', 'angular', 'vue', 'django', 'flask', 'spring', 'laravel', 'rails', 'express']):
                skill_categories['frameworks'].append(skill)
            elif any(db in skill for db in ['sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'cassandra']):
                skill_categories['databases'].append(skill)
            elif any(cloud in skill for cloud in ['aws', 'azure', 'gcp', 'docker', 'kubernetes']):
                skill_categories['cloud_platforms'].append(skill)
            elif any(tool in skill for tool in ['git', 'jenkins', 'terraform', 'ansible']):
                skill_categories['tools'].append(skill)
            elif any(method in skill for method in ['agile', 'scrum', 'devops', 'ci/cd']):
                skill_categories['methodologies'].append(skill)
            elif any(ai in skill for ai in ['machine learning', 'ai', 'tensorflow', 'pytorch']):
                skill_categories['ai_ml'].append(skill)
            elif any(ds in skill for ds in ['data science', 'pandas', 'numpy', 'tableau']):
                skill_categories['data_science'].append(skill)
                
        analysis = {
            'skills': skills,
            'skill_categories': skill_categories,
            'experiences': experiences,
            'education': education,
            'total_experience_years': total_experience,
            'experience_level': experience_level,
            'skill_count': len(skills),
            'recommended_keywords': self.generate_recommended_keywords(skills, experience_level)
        }
        
        return analysis
        
    def generate_recommended_keywords(self, skills: List[str], experience_level: str) -> List[str]:
        keywords = []
        
        if experience_level == "entry":
            keywords.extend(["entry level", "junior", "graduate", "intern"])
        elif experience_level == "mid":
            keywords.extend(["mid level", "experienced", "3+ years"])
        else:
            keywords.extend(["senior", "lead", "principal", "5+ years", "10+ years"])
            
        for skill in skills[:10]:
            keywords.append(skill)
            
        if any(skill in skills for skill in ['python', 'java', 'javascript']):
            keywords.extend(["software engineer", "developer", "programmer"])
        if any(skill in skills for skill in ['react', 'angular', 'vue']):
            keywords.extend(["frontend developer", "ui developer", "web developer"])
        if any(skill in skills for skill in ['django', 'flask', 'spring', 'express']):
            keywords.extend(["backend developer", "api developer", "server developer"])
        if any(skill in skills for skill in ['machine learning', 'ai', 'tensorflow']):
            keywords.extend(["ml engineer", "ai engineer", "data scientist"])
        if any(skill in skills for skill in ['aws', 'azure', 'docker', 'kubernetes']):
            keywords.extend(["devops engineer", "cloud engineer", "platform engineer"])
            
        return list(set(keywords))

if __name__ == "__main__":
    analyzer = ResumeAnalyzer("resume.txt")
    analysis = analyzer.analyze_resume()
    
    print("Resume Analysis Results:")
    print("=" * 50)
    print(f"Total Skills Found: {analysis.get('skill_count', 0)}")
    print(f"Experience Level: {analysis.get('experience_level', 'Unknown')}")
    print(f"Total Experience: {analysis.get('total_experience_years', 0)} years")
    print(f"Recommended Keywords: {', '.join(analysis.get('recommended_keywords', [])[:10])}")