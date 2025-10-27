import schedule
import time
import logging
from datetime import datetime
from job_application_bot import JobApplicationBot

class JobScheduler:
    def __init__(self):
        self.bot = JobApplicationBot()
        self.setup_logging()
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('scheduler.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def run_daily_job_search(self):
        try:
            self.logger.info("Starting scheduled job application cycle...")
            success = self.bot.run_daily_application_cycle()
            
            if success:
                self.logger.info("Daily job application cycle completed successfully")
                self.bot.generate_report()
            else:
                self.logger.error("Daily job application cycle failed")
                
        except Exception as e:
            self.logger.error(f"Error in scheduled job search: {str(e)}")
            
    def run_weekly_report(self):
        try:
            self.logger.info("Generating weekly report...")
            report = self.bot.generate_report()
            if report:
                self.logger.info(f"Weekly report generated: {report['total_applications']} total applications")
        except Exception as e:
            self.logger.error(f"Error generating weekly report: {str(e)}")
            
    def setup_schedule(self):
        schedule.every().monday.at("09:00").do(self.run_daily_job_search)
        schedule.every().tuesday.at("09:00").do(self.run_daily_job_search)
        schedule.every().wednesday.at("09:00").do(self.run_daily_job_search)
        schedule.every().thursday.at("09:00").do(self.run_daily_job_search)
        schedule.every().friday.at("09:00").do(self.run_daily_job_search)
        
        schedule.every().monday.at("14:00").do(self.run_daily_job_search)
        schedule.every().tuesday.at("14:00").do(self.run_daily_job_search)
        schedule.every().wednesday.at("14:00").do(self.run_daily_job_search)
        schedule.every().thursday.at("14:00").do(self.run_daily_job_search)
        schedule.every().friday.at("14:00").do(self.run_daily_job_search)
        
        schedule.every().sunday.at("18:00").do(self.run_weekly_report)
        
        self.logger.info("Job application schedule configured:")
        self.logger.info("- Weekdays 9:00 AM: Job application cycle")
        self.logger.info("- Weekdays 2:00 PM: Additional job search")
        self.logger.info("- Sunday 6:00 PM: Weekly report generation")
        
    def run_scheduler(self):
        self.setup_schedule()
        
        self.logger.info("Job Application Scheduler started...")
        self.logger.info("Press Ctrl+C to stop the scheduler")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)
        except KeyboardInterrupt:
            self.logger.info("Scheduler stopped by user")
        except Exception as e:
            self.logger.error(f"Scheduler error: {str(e)}")

if __name__ == "__main__":
    scheduler = JobScheduler()
    scheduler.run_scheduler()