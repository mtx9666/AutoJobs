import time
import random
import json
import os
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd
from faker import Faker
import logging

class JobApplicationBot:
    def __init__(self, config_file="config.json"):
        self.fake = Faker()
        self.setup_logging()
        self.load_config(config_file)
        self.driver = None
        self.applied_jobs = []
        self.load_applied_jobs()
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('job_bot.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def load_config(self, config_file):
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                self.config = json.load(f)
        else:
            self.config = self.create_default_config()
            self.save_config()
            
    def create_default_config(self):
        return {
            "indeed_email": "",
            "indeed_password": "",
            "profile": {
                "first_name": "",
                "last_name": "",
                "phone": "",
                "location": "",
                "resume_path": "",
                "cover_letter_template": ""
            },
            "job_search": {
                "keywords": ["python developer", "software engineer", "data scientist"],
                "location": "Remote",
                "job_type": "fulltime",
                "experience_level": "mid",
                "max_applications_per_day": 10,
                "min_salary": 50000,
                "exclude_companies": []
            },
            "application_settings": {
                "min_delay_between_applications": 30,
                "max_delay_between_applications": 120,
                "randomize_responses": True,
                "skip_questions": ["salary", "availability", "relocation"]
            }
        }
        
    def save_config(self):
        with open('config.json', 'w') as f:
            json.dump(self.config, f, indent=4)
            
    def load_applied_jobs(self):
        if os.path.exists('applied_jobs.json'):
            with open('applied_jobs.json', 'r') as f:
                self.applied_jobs = json.load(f)
                
    def save_applied_jobs(self):
        with open('applied_jobs.json', 'w') as f:
            json.dump(self.applied_jobs, f, indent=4)
            
    def setup_driver(self):
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
    def login_to_indeed(self):
        try:
            self.logger.info("Logging into Indeed...")
            self.driver.get("https://secure.indeed.com/account/login")
            
            email_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "login-email-input"))
            )
            email_field.send_keys(self.config["indeed_email"])
            
            password_field = self.driver.find_element(By.ID, "login-password-input")
            password_field.send_keys(self.config["indeed_password"])
            
            login_button = self.driver.find_element(By.ID, "login-submit-button")
            login_button.click()
            
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "gnav"))
            )
            self.logger.info("Successfully logged into Indeed")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to login to Indeed: {str(e)}")
            return False
            
    def search_jobs(self, keyword, location):
        try:
            self.logger.info(f"Searching for jobs: {keyword} in {location}")
            
            self.driver.get("https://www.indeed.com/jobs")
            
            what_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "text-input-what"))
            )
            what_field.clear()
            what_field.send_keys(keyword)
            
            where_field = self.driver.find_element(By.ID, "text-input-where")
            where_field.clear()
            where_field.send_keys(location)
            
            search_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            search_button.click()
            
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "jobsearch-ResultsList"))
            )
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to search jobs: {str(e)}")
            return False
            
    def get_job_listings(self):
        try:
            jobs = []
            job_cards = self.driver.find_elements(By.CSS_SELECTOR, "[data-jk]")
            
            for card in job_cards:
                try:
                    job_id = card.get_attribute("data-jk")
                    if not job_id or job_id in [job["id"] for job in self.applied_jobs]:
                        continue
                        
                    title_element = card.find_element(By.CSS_SELECTOR, "h2 a")
                    title = title_element.text.strip()
                    company_element = card.find_element(By.CSS_SELECTOR, "[data-testid='company-name']")
                    company = company_element.text.strip()
                    
                    if company.lower() in [c.lower() for c in self.config["job_search"]["exclude_companies"]]:
                        continue
                        
                    location_element = card.find_element(By.CSS_SELECTOR, "[data-testid='job-location']")
                    location = location_element.text.strip()
                    
                    salary_element = card.find_elements(By.CSS_SELECTOR, "[data-testid='attribute_snippet_testid']")
                    salary = salary_element[0].text.strip() if salary_element else "Not specified"
                    
                    if self.check_salary_requirements(salary):
                        jobs.append({
                            "id": job_id,
                            "title": title,
                            "company": company,
                            "location": location,
                            "salary": salary,
                            "url": f"https://www.indeed.com/viewjob?jk={job_id}"
                        })
                        
                except Exception as e:
                    self.logger.warning(f"Error parsing job card: {str(e)}")
                    continue
                    
            return jobs
            
        except Exception as e:
            self.logger.error(f"Failed to get job listings: {str(e)}")
            return []
            
    def check_salary_requirements(self, salary_text):
        if "Not specified" in salary_text:
            return True
            
        try:
            import re
            numbers = re.findall(r'\$?(\d+(?:,\d{3})*(?:\.\d{2})?)', salary_text.replace(',', ''))
            if numbers:
                salary = int(numbers[0].replace(',', ''))
                return salary >= self.config["job_search"]["min_salary"]
        except:
            pass
            
        return True
        
    def apply_to_job(self, job):
        try:
            self.logger.info(f"Applying to: {job['title']} at {job['company']}")
            
            self.driver.get(job["url"])
            
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "h1"))
            )
            
            apply_buttons = self.driver.find_elements(By.CSS_SELECTOR, 
                "button[data-testid='indeed-apply-button'], button[aria-label*='Apply'], a[data-testid='indeed-apply-button']")
            
            if not apply_buttons:
                self.logger.warning(f"No apply button found for {job['title']}")
                return False
                
            apply_button = apply_buttons[0]
            apply_button.click()
            
            time.sleep(3)
            
            if self.handle_indeed_apply():
                self.applied_jobs.append({
                    "id": job["id"],
                    "title": job["title"],
                    "company": job["company"],
                    "applied_date": datetime.now().isoformat(),
                    "status": "applied"
                })
                self.save_applied_jobs()
                self.logger.info(f"Successfully applied to {job['title']}")
                return True
            else:
                self.logger.warning(f"Failed to complete application for {job['title']}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error applying to job {job['title']}: {str(e)}")
            return False
            
    def handle_indeed_apply(self):
        try:
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "form, [data-testid='apply-modal']"))
            )
            
            self.fill_application_form()
            
            submit_buttons = self.driver.find_elements(By.CSS_SELECTOR, 
                "button[type='submit'], button[data-testid='submit-button'], button[aria-label*='Submit']")
            
            if submit_buttons:
                submit_buttons[0].click()
                time.sleep(3)
                return True
                
            return False
            
        except Exception as e:
            self.logger.error(f"Error handling Indeed apply: {str(e)}")
            return False
            
    def fill_application_form(self):
        try:
            profile = self.config["profile"]
            
            name_fields = self.driver.find_elements(By.CSS_SELECTOR, 
                "input[name*='name'], input[placeholder*='name'], input[id*='name']")
            for field in name_fields:
                if "first" in field.get_attribute("name").lower() or "given" in field.get_attribute("name").lower():
                    field.clear()
                    field.send_keys(profile["first_name"])
                elif "last" in field.get_attribute("name").lower() or "family" in field.get_attribute("name").lower():
                    field.clear()
                    field.send_keys(profile["last_name"])
                    
            phone_fields = self.driver.find_elements(By.CSS_SELECTOR, 
                "input[name*='phone'], input[type='tel'], input[placeholder*='phone']")
            for field in phone_fields:
                field.clear()
                field.send_keys(profile["phone"])
                
            email_fields = self.driver.find_elements(By.CSS_SELECTOR, 
                "input[name*='email'], input[type='email'], input[placeholder*='email']")
            for field in email_fields:
                field.clear()
                field.send_keys(self.config["indeed_email"])
                
            location_fields = self.driver.find_elements(By.CSS_SELECTOR, 
                "input[name*='location'], input[placeholder*='location'], input[id*='location']")
            for field in location_fields:
                field.clear()
                field.send_keys(profile["location"])
                
            file_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
            for file_input in file_inputs:
                if "resume" in file_input.get_attribute("name").lower() or "cv" in file_input.get_attribute("name").lower():
                    if profile["resume_path"] and os.path.exists(profile["resume_path"]):
                        file_input.send_keys(os.path.abspath(profile["resume_path"]))
                        
            textareas = self.driver.find_elements(By.CSS_SELECTOR, "textarea")
            for textarea in textareas:
                if "cover" in textarea.get_attribute("name").lower() or "letter" in textarea.get_attribute("name").lower():
                    if profile["cover_letter_template"]:
                        textarea.clear()
                        textarea.send_keys(profile["cover_letter_template"])
                        
            self.handle_dropdowns()
            self.handle_checkboxes()
            self.handle_radio_buttons()
            
        except Exception as e:
            self.logger.error(f"Error filling application form: {str(e)}")
            
    def handle_dropdowns(self):
        try:
            dropdowns = self.driver.find_elements(By.CSS_SELECTOR, "select")
            for dropdown in dropdowns:
                try:
                    dropdown.click()
                    options = dropdown.find_elements(By.CSS_SELECTOR, "option")
                    if options:
                        random_option = random.choice(options[1:]) if len(options) > 1 else options[0]
                        random_option.click()
                except:
                    continue
        except Exception as e:
            self.logger.warning(f"Error handling dropdowns: {str(e)}")
            
    def handle_checkboxes(self):
        try:
            checkboxes = self.driver.find_elements(By.CSS_SELECTOR, "input[type='checkbox']")
            for checkbox in checkboxes:
                try:
                    if not checkbox.is_selected() and random.choice([True, False]):
                        checkbox.click()
                except:
                    continue
        except Exception as e:
            self.logger.warning(f"Error handling checkboxes: {str(e)}")
            
    def handle_radio_buttons(self):
        try:
            radio_groups = {}
            radio_buttons = self.driver.find_elements(By.CSS_SELECTOR, "input[type='radio']")
            
            for radio in radio_buttons:
                name = radio.get_attribute("name")
                if name not in radio_groups:
                    radio_groups[name] = []
                radio_groups[name].append(radio)
                
            for group_name, radios in radio_groups.items():
                if radios and random.choice([True, False]):
                    random.choice(radios).click()
                    
        except Exception as e:
            self.logger.warning(f"Error handling radio buttons: {str(e)}")
            
    def random_delay(self):
        min_delay = self.config["application_settings"]["min_delay_between_applications"]
        max_delay = self.config["application_settings"]["max_delay_between_applications"]
        delay = random.randint(min_delay, max_delay)
        self.logger.info(f"Waiting {delay} seconds before next application...")
        time.sleep(delay)
        
    def run_daily_application_cycle(self):
        try:
            self.setup_driver()
            
            if not self.login_to_indeed():
                return False
                
            max_applications = self.config["job_search"]["max_applications_per_day"]
            applications_today = 0
            
            for keyword in self.config["job_search"]["keywords"]:
                if applications_today >= max_applications:
                    break
                    
                if not self.search_jobs(keyword, self.config["job_search"]["location"]):
                    continue
                    
                jobs = self.get_job_listings()
                self.logger.info(f"Found {len(jobs)} jobs for keyword: {keyword}")
                
                for job in jobs:
                    if applications_today >= max_applications:
                        break
                        
                    if self.apply_to_job(job):
                        applications_today += 1
                        self.random_delay()
                        
            self.logger.info(f"Daily cycle complete. Applied to {applications_today} jobs.")
            return True
            
        except Exception as e:
            self.logger.error(f"Error in daily application cycle: {str(e)}")
            return False
        finally:
            if self.driver:
                self.driver.quit()
                
    def generate_report(self):
        try:
            report = {
                "total_applications": len(self.applied_jobs),
                "applications_today": len([job for job in self.applied_jobs 
                    if datetime.fromisoformat(job["applied_date"]).date() == datetime.now().date()]),
                "companies_applied": list(set([job["company"] for job in self.applied_jobs])),
                "recent_applications": self.applied_jobs[-10:] if self.applied_jobs else []
            }
            
            with open("application_report.json", "w") as f:
                json.dump(report, f, indent=4)
                
            self.logger.info(f"Report generated: {report['total_applications']} total applications")
            return report
            
        except Exception as e:
            self.logger.error(f"Error generating report: {str(e)}")
            return None

if __name__ == "__main__":
    bot = JobApplicationBot()
    
    print("🤖 Job Application Bot")
    print("=" * 50)
    print("1. Run daily application cycle")
    print("2. Generate application report")
    print("3. Update configuration")
    print("4. Exit")
    
    choice = input("\nSelect an option (1-4): ")
    
    if choice == "1":
        print("\nStarting daily application cycle...")
        bot.run_daily_application_cycle()
    elif choice == "2":
        print("\nGenerating report...")
        bot.generate_report()
    elif choice == "3":
        print("\nPlease edit config.json file to update settings")
    else:
        print("Goodbye!")