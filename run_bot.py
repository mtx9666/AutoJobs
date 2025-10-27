#!/usr/bin/env python3

import sys
import os
import json
import logging
from datetime import datetime
from job_application_bot import JobApplicationBot
from resume_analyzer import ResumeAnalyzer
from job_matcher import JobMatcher
from scheduler import JobScheduler

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'jobbot_{datetime.now().strftime("%Y%m%d")}.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def print_banner():
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                    🤖 JobBot v1.0.0                          ║
    ║              Automated Job Application System                 ║
    ║                                                              ║
    ║  Features:                                                   ║
    ║  • Automated Indeed applications                             ║
    ║  • AI-powered job matching                                   ║
    ║  • Resume analysis & optimization                            ║
    ║  • Scheduled application cycles                              ║
    ║  • Advanced anti-detection                                   ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_config():
    if not os.path.exists('config.json'):
        print("❌ Configuration file not found!")
        print("Please create config.json with your settings.")
        return False
    
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    required_fields = ['indeed_email', 'indeed_password']
    missing_fields = [field for field in required_fields if not config.get(field)]
    
    if missing_fields:
        print(f"❌ Missing required configuration: {', '.join(missing_fields)}")
        return False
    
    if not config.get('profile', {}).get('resume_path'):
        print("⚠️  Warning: No resume path specified in configuration")
    
    return True

def run_single_cycle():
    print("\n🚀 Starting single application cycle...")
    bot = JobApplicationBot()
    
    try:
        success = bot.run_daily_application_cycle()
        if success:
            print("✅ Application cycle completed successfully!")
            bot.generate_report()
        else:
            print("❌ Application cycle failed. Check logs for details.")
    except Exception as e:
        print(f"❌ Error during application cycle: {str(e)}")
        logging.error(f"Application cycle error: {str(e)}")

def run_scheduler():
    print("\n⏰ Starting automated scheduler...")
    print("Press Ctrl+C to stop the scheduler")
    
    scheduler = JobScheduler()
    try:
        scheduler.run_scheduler()
    except KeyboardInterrupt:
        print("\n🛑 Scheduler stopped by user")
    except Exception as e:
        print(f"❌ Scheduler error: {str(e)}")
        logging.error(f"Scheduler error: {str(e)}")

def analyze_resume():
    print("\n📄 Analyzing resume...")
    
    config_file = 'config.json'
    if os.path.exists(config_file):
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        resume_path = config.get('profile', {}).get('resume_path', 'resume.txt')
        if not os.path.exists(resume_path):
            print(f"❌ Resume file not found: {resume_path}")
            return
    
    try:
        analyzer = ResumeAnalyzer(resume_path)
        analysis = analyzer.analyze_resume()
        
        print("\n📊 Resume Analysis Results:")
        print("=" * 50)
        print(f"Total Skills: {analysis.get('skill_count', 0)}")
        print(f"Experience Level: {analysis.get('experience_level', 'Unknown')}")
        print(f"Total Experience: {analysis.get('total_experience_years', 0)} years")
        print(f"\nTop Skills:")
        for skill in analysis.get('skills', [])[:10]:
            print(f"  • {skill}")
        print(f"\nRecommended Keywords:")
        for keyword in analysis.get('recommended_keywords', [])[:10]:
            print(f"  • {keyword}")
            
    except Exception as e:
        print(f"❌ Resume analysis error: {str(e)}")
        logging.error(f"Resume analysis error: {str(e)}")

def test_job_matching():
    print("\n🎯 Testing job matching...")
    
    try:
        matcher = JobMatcher()
        
        sample_job = {
            'title': 'Senior Python Developer',
            'company': 'Tech Corp',
            'location': 'Remote',
            'description': 'We are looking for a Senior Python Developer with 5+ years of experience in Python, Django, and AWS. Experience with React and SQL is a plus.',
            'salary': 120000
        }
        
        user_profile = {
            'skills': ['python', 'javascript', 'react', 'sql', 'aws'],
            'total_experience_years': 3
        }
        
        match_result = matcher.calculate_job_match_score(
            sample_job['description'],
            user_profile['skills'],
            user_profile['total_experience_years'],
            sample_job
        )
        
        print("\n📊 Job Match Analysis:")
        print("=" * 50)
        print(f"Overall Score: {match_result['overall_score']}%")
        print(f"Skill Score: {match_result['skill_score']}%")
        print(f"Experience Score: {match_result['experience_score']}%")
        print(f"Recommendation: {match_result['recommendation']}")
        print(f"Matched Skills: {', '.join(match_result['matched_skills'])}")
        print(f"Missing Skills: {', '.join(match_result['missing_skills'])}")
        
    except Exception as e:
        print(f"❌ Job matching test error: {str(e)}")
        logging.error(f"Job matching test error: {str(e)}")

def show_application_stats():
    print("\n📈 Application Statistics:")
    print("=" * 50)
    
    try:
        if os.path.exists('applied_jobs.json'):
            with open('applied_jobs.json', 'r') as f:
                applied_jobs = json.load(f)
            
            total_applications = len(applied_jobs)
            today = datetime.now().date()
            today_applications = len([job for job in applied_jobs 
                if datetime.fromisoformat(job['applied_date']).date() == today])
            
            companies = list(set([job['company'] for job in applied_jobs]))
            
            print(f"Total Applications: {total_applications}")
            print(f"Applications Today: {today_applications}")
            print(f"Companies Applied To: {len(companies)}")
            print(f"Recent Applications:")
            
            for job in applied_jobs[-5:]:
                applied_date = datetime.fromisoformat(job['applied_date']).strftime('%Y-%m-%d')
                print(f"  • {job['title']} at {job['company']} ({applied_date})")
        else:
            print("No application data found.")
            
    except Exception as e:
        print(f"❌ Error loading statistics: {str(e)}")

def main():
    setup_logging()
    print_banner()
    
    if not check_config():
        sys.exit(1)
    
    while True:
        print("\n" + "="*60)
        print("🤖 JobBot - Main Menu")
        print("="*60)
        print("1. 🚀 Run Single Application Cycle")
        print("2. ⏰ Start Automated Scheduler")
        print("3. 📄 Analyze Resume")
        print("4. 🎯 Test Job Matching")
        print("5. 📈 Show Application Statistics")
        print("6. ⚙️  Configuration Help")
        print("7. ❌ Exit")
        print("="*60)
        
        try:
            choice = input("\nSelect an option (1-7): ").strip()
            
            if choice == '1':
                run_single_cycle()
            elif choice == '2':
                run_scheduler()
            elif choice == '3':
                analyze_resume()
            elif choice == '4':
                test_job_matching()
            elif choice == '5':
                show_application_stats()
            elif choice == '6':
                show_config_help()
            elif choice == '7':
                print("\n👋 Goodbye! Happy job hunting!")
                break
            else:
                print("❌ Invalid option. Please select 1-7.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye! Happy job hunting!")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {str(e)}")
            logging.error(f"Unexpected error: {str(e)}")

def show_config_help():
    help_text = """
    ⚙️  Configuration Help
    ====================
    
    Edit config.json with your information:
    
    1. Indeed Credentials:
       - indeed_email: Your Indeed account email
       - indeed_password: Your Indeed account password
    
    2. Profile Information:
       - first_name: Your first name
       - last_name: Your last name
       - phone: Your phone number
       - location: Your preferred work location
       - resume_path: Path to your resume file
       - cover_letter_template: Your cover letter template
    
    3. Job Search Settings:
       - keywords: List of job search keywords
       - location: Preferred job location
       - max_applications_per_day: Maximum daily applications
       - min_salary: Minimum salary requirement
       - exclude_companies: Companies to avoid
    
    4. Application Settings:
       - min_delay_between_applications: Minimum delay (seconds)
       - max_delay_between_applications: Maximum delay (seconds)
       - randomize_responses: Randomize form responses
       - skip_questions: Questions to skip
    
    Example config.json:
    {
        "indeed_email": "your_email@example.com",
        "indeed_password": "your_password",
        "profile": {
            "first_name": "John",
            "last_name": "Doe",
            "phone": "+1234567890",
            "location": "San Francisco, CA",
            "resume_path": "resume.pdf",
            "cover_letter_template": "Dear Hiring Manager..."
        },
        "job_search": {
            "keywords": ["python developer", "software engineer"],
            "location": "Remote",
            "max_applications_per_day": 10,
            "min_salary": 50000,
            "exclude_companies": ["amazon", "facebook"]
        }
    }
    """
    print(help_text)

if __name__ == "__main__":
    main()