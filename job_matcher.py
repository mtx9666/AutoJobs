import re
import json
from typing import Dict, List, Tuple
from datetime import datetime
import logging

class JobMatcher:
    def __init__(self, config_file="config.json"):
        self.config = self.load_config(config_file)
        self.setup_logging()
        
    def setup_logging(self):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def load_config(self, config_file):
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
            
    def calculate_job_match_score(self, job_description: str, user_skills: List[str], 
                                 user_experience: int, job_requirements: Dict) -> Dict:
        
        job_desc_lower = job_description.lower()
        
        skill_matches = 0
        matched_skills = []
        for skill in user_skills:
            if skill.lower() in job_desc_lower:
                skill_matches += 1
                matched_skills.append(skill)
                
        skill_score = (skill_matches / len(user_skills)) * 100 if user_skills else 0
        
        experience_score = self.calculate_experience_score(job_requirements, user_experience)
        location_score = self.calculate_location_score(job_requirements)
        salary_score = self.calculate_salary_score(job_requirements)
        company_score = self.calculate_company_score(job_requirements)
        
        weights = {
            'skills': 0.4,
            'experience': 0.25,
            'location': 0.15,
            'salary': 0.1,
            'company': 0.1
        }
        
        overall_score = (
            skill_score * weights['skills'] +
            experience_score * weights['experience'] +
            location_score * weights['location'] +
            salary_score * weights['salary'] +
            company_score * weights['company']
        )
        
        return {
            'overall_score': round(overall_score, 2),
            'skill_score': round(skill_score, 2),
            'experience_score': round(experience_score, 2),
            'location_score': round(location_score, 2),
            'salary_score': round(salary_score, 2),
            'company_score': round(company_score, 2),
            'matched_skills': matched_skills,
            'missing_skills': self.find_missing_skills(job_description, user_skills),
            'recommendation': self.get_recommendation(overall_score)
        }
        
    def calculate_experience_score(self, job_requirements: Dict, user_experience: int) -> float:
        required_experience = job_requirements.get('required_experience', 0)
        
        if user_experience >= required_experience:
            return 100.0
        elif user_experience >= required_experience * 0.8:
            return 80.0
        elif user_experience >= required_experience * 0.6:
            return 60.0
        else:
            return max(0, 100 - (required_experience - user_experience) * 10)
            
    def calculate_location_score(self, job_requirements: Dict) -> float:
        job_location = job_requirements.get('location', '').lower()
        preferred_location = self.config.get('job_search', {}).get('location', '').lower()
        
        if 'remote' in job_location or 'remote' in preferred_location:
            return 100.0
        elif preferred_location in job_location or job_location in preferred_location:
            return 100.0
        elif any(city in job_location for city in preferred_location.split(',')):
            return 80.0
        else:
            return 50.0
            
    def calculate_salary_score(self, job_requirements: Dict) -> float:
        job_salary = job_requirements.get('salary', 0)
        min_salary = self.config.get('job_search', {}).get('min_salary', 0)
        
        if job_salary == 0:
            return 75.0
        elif job_salary >= min_salary:
            return 100.0
        elif job_salary >= min_salary * 0.9:
            return 90.0
        elif job_salary >= min_salary * 0.8:
            return 80.0
        else:
            return max(0, (job_salary / min_salary) * 100)
            
    def calculate_company_score(self, job_requirements: Dict) -> float:
        company = job_requirements.get('company', '').lower()
        excluded_companies = [c.lower() for c in self.config.get('job_search', {}).get('exclude_companies', [])]
        
        if company in excluded_companies:
            return 0.0
        else:
            return 100.0
            
    def find_missing_skills(self, job_description: str, user_skills: List[str]) -> List[str]:
        skill_keywords = [
            'python', 'java', 'javascript', 'typescript', 'react', 'angular', 'vue',
            'node.js', 'express', 'django', 'flask', 'spring', 'laravel', 'php',
            'ruby', 'rails', 'go', 'golang', 'rust', 'c++', 'c#', '.net',
            'swift', 'kotlin', 'scala', 'html', 'css', 'sass', 'scss',
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'cassandra',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins',
            'git', 'linux', 'unix', 'rest', 'graphql', 'api', 'microservices',
            'agile', 'scrum', 'devops', 'ci/cd', 'machine learning', 'ai',
            'tensorflow', 'pytorch', 'pandas', 'numpy', 'data science'
        ]
        
        job_desc_lower = job_description.lower()
        missing_skills = []
        
        for skill in skill_keywords:
            if skill in job_desc_lower and skill not in [s.lower() for s in user_skills]:
                missing_skills.append(skill)
                
        return missing_skills[:10]
        
    def get_recommendation(self, overall_score: float) -> str:
        if overall_score >= 90:
            return "Excellent match! Apply immediately."
        elif overall_score >= 80:
            return "Very good match. Highly recommended to apply."
        elif overall_score >= 70:
            return "Good match. Worth applying."
        elif overall_score >= 60:
            return "Decent match. Consider applying if interested."
        elif overall_score >= 50:
            return "Moderate match. Apply if you're interested in the company/role."
        else:
            return "Poor match. Consider skipping unless you're very interested."
            
    def rank_jobs(self, jobs: List[Dict], user_profile: Dict) -> List[Dict]:
        user_skills = user_profile.get('skills', [])
        user_experience = user_profile.get('total_experience_years', 0)
        
        ranked_jobs = []
        
        for job in jobs:
            job_requirements = {
                'required_experience': self.extract_required_experience(job.get('description', '')),
                'location': job.get('location', ''),
                'salary': self.extract_salary(job.get('description', '')),
                'company': job.get('company', '')
            }
            
            match_data = self.calculate_job_match_score(
                job.get('description', ''),
                user_skills,
                user_experience,
                job_requirements
            )
            
            job['match_data'] = match_data
            ranked_jobs.append(job)
            
        ranked_jobs.sort(key=lambda x: x['match_data']['overall_score'], reverse=True)
        
        return ranked_jobs
        
    def extract_required_experience(self, job_description: str) -> int:
        experience_patterns = [
            r'(\d+)\+?\s*years?\s*of\s*experience',
            r'(\d+)\+?\s*years?\s*in\s*[a-zA-Z\s]+',
            r'minimum\s*of\s*(\d+)\s*years?',
            r'at\s*least\s*(\d+)\s*years?'
        ]
        
        for pattern in experience_patterns:
            match = re.search(pattern, job_description, re.IGNORECASE)
            if match:
                return int(match.group(1))
                
        return 0
        
    def extract_salary(self, job_description: str) -> int:
        salary_patterns = [
            r'\$(\d{1,3}(?:,\d{3})*(?:,\d{3})*)\s*[-–—]\s*\$(\d{1,3}(?:,\d{3})*(?:,\d{3})*)',
            r'\$(\d{1,3}(?:,\d{3})*(?:,\d{3})*)\s*per\s*year',
            r'\$(\d{1,3}(?:,\d{3})*(?:,\d{3})*)\s*annually',
            r'(\d{1,3}(?:,\d{3})*(?:,\d{3})*)\s*k\s*per\s*year',
            r'(\d{1,3}(?:,\d{3})*(?:,\d{3})*)\s*k\s*annually'
        ]
        
        for pattern in salary_patterns:
            match = re.search(pattern, job_description, re.IGNORECASE)
            if match:
                if len(match.groups()) == 2:
                    return int(match.group(1).replace(',', ''))
                else:
                    salary_str = match.group(1).replace(',', '')
                    if 'k' in match.group(0).lower():
                        return int(salary_str) * 1000
                    else:
                        return int(salary_str)
                        
        return 0
        
    def generate_application_strategy(self, job: Dict) -> Dict:
        match_data = job.get('match_data', {})
        overall_score = match_data.get('overall_score', 0)
        matched_skills = match_data.get('matched_skills', [])
        missing_skills = match_data.get('missing_skills', [])
        
        strategy = {
            'priority': 'high' if overall_score >= 80 else 'medium' if overall_score >= 60 else 'low',
            'cover_letter_focus': self.generate_cover_letter_focus(matched_skills, missing_skills),
            'resume_highlights': matched_skills[:5],
            'skill_gaps': missing_skills[:5],
            'application_timing': self.get_application_timing(overall_score),
            'follow_up_strategy': self.get_follow_up_strategy(overall_score)
        }
        
        return strategy
        
    def generate_cover_letter_focus(self, matched_skills: List[str], missing_skills: List[str]) -> str:
        if matched_skills:
            focus = f"Highlight your experience with {', '.join(matched_skills[:3])}"
            if missing_skills:
                focus += f" and express enthusiasm to learn {', '.join(missing_skills[:2])}"
        else:
            focus = "Emphasize your transferable skills and eagerness to learn"
            
        return focus
        
    def get_application_timing(self, overall_score: float) -> str:
        if overall_score >= 90:
            return "Apply immediately - this is a perfect match"
        elif overall_score >= 80:
            return "Apply within 24 hours - high priority"
        elif overall_score >= 70:
            return "Apply within 3 days - good match"
        else:
            return "Apply when convenient - moderate priority"
            
    def get_follow_up_strategy(self, overall_score: float) -> str:
        if overall_score >= 80:
            return "Follow up after 1 week if no response"
        elif overall_score >= 60:
            return "Follow up after 2 weeks if no response"
        else:
            return "Follow up after 3 weeks if no response"

if __name__ == "__main__":
    matcher = JobMatcher()
    
    user_profile = {
        'skills': ['python', 'javascript', 'react', 'sql', 'aws'],
        'total_experience_years': 3
    }
    
    sample_job = {
        'title': 'Senior Python Developer',
        'company': 'Tech Corp',
        'location': 'Remote',
        'description': 'We are looking for a Senior Python Developer with 5+ years of experience in Python, Django, and AWS. Experience with React and SQL is a plus.',
        'salary': 120000
    }
    
    match_result = matcher.calculate_job_match_score(
        sample_job['description'],
        user_profile['skills'],
        user_profile['total_experience_years'],
        sample_job
    )
    
    print("Job Match Analysis:")
    print(f"Overall Score: {match_result['overall_score']}%")
    print(f"Recommendation: {match_result['recommendation']}")
    print(f"Matched Skills: {', '.join(match_result['matched_skills'])}")
    print(f"Missing Skills: {', '.join(match_result['missing_skills'])}")