# JobBot - Automated Job Application System

A sophisticated AI-powered job application automation system that intelligently applies to jobs on Indeed and other job boards using Selenium WebDriver. Features advanced job matching, resume analysis, and automated scheduling.

## 🚀 Features

### Core Functionality
- **Automated Job Applications**: Apply to jobs on Indeed with intelligent form filling
- **Smart Job Matching**: AI-powered job matching based on skills, experience, and preferences
- **Resume Analysis**: Automatic extraction and analysis of skills and experience from resume
- **Scheduled Applications**: Automated daily/weekly job application cycles
- **Application Tracking**: Complete history of applications with success rates

### Advanced Features
- **Anti-Detection**: Advanced techniques to avoid bot detection
- **Rate Limiting**: Intelligent delays between applications to appear human
- **Company Filtering**: Exclude specific companies from applications
- **Salary Filtering**: Only apply to jobs meeting minimum salary requirements
- **Skill Gap Analysis**: Identify missing skills for job requirements
- **Application Strategy**: Generate personalized application strategies

### Safety & Compliance
- **Human-like Behavior**: Random delays and realistic interaction patterns
- **Error Handling**: Robust error handling and recovery mechanisms
- **Logging**: Comprehensive logging for monitoring and debugging
- **Configuration**: Easy configuration through JSON files

## 📋 Prerequisites

- Python 3.8+
- Chrome browser installed
- Indeed account
- Resume file (PDF or text)

## 🛠️ Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd jobbot
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Install Chrome WebDriver**
```bash
# WebDriver is automatically managed by webdriver-manager
```

4. **Configure your settings**
```bash
# Edit config.json with your information
```

## ⚙️ Configuration

Edit `config.json` with your details:

```json
{
    "indeed_email": "your_email@example.com",
    "indeed_password": "your_password",
    "profile": {
        "first_name": "John",
        "last_name": "Doe",
        "phone": "+1234567890",
        "location": "San Francisco, CA",
        "resume_path": "resume.pdf",
        "cover_letter_template": "Your cover letter template..."
    },
    "job_search": {
        "keywords": ["python developer", "software engineer"],
        "location": "Remote",
        "max_applications_per_day": 10,
        "min_salary": 50000,
        "exclude_companies": ["amazon", "facebook"]
    }
}
```

## 🚀 Usage

### Basic Usage

1. **Run single application cycle**
```bash
python job_application_bot.py
```

2. **Run scheduled applications**
```bash
python scheduler.py
```

3. **Analyze your resume**
```bash
python resume_analyzer.py
```

4. **Test job matching**
```bash
python job_matcher.py
```

### Advanced Usage

#### Custom Application Strategy
```python
from job_application_bot import JobApplicationBot
from job_matcher import JobMatcher

bot = JobApplicationBot()
matcher = JobMatcher()

# Get job recommendations
jobs = bot.get_job_listings()
ranked_jobs = matcher.rank_jobs(jobs, user_profile)

# Apply to top matches only
for job in ranked_jobs[:5]:  # Top 5 matches
    if job['match_data']['overall_score'] >= 80:
        bot.apply_to_job(job)
```

#### Resume Analysis
```python
from resume_analyzer import ResumeAnalyzer

analyzer = ResumeAnalyzer("resume.pdf")
analysis = analyzer.analyze_resume()

print(f"Skills: {analysis['skills']}")
print(f"Experience Level: {analysis['experience_level']}")
print(f"Recommended Keywords: {analysis['recommended_keywords']}")
```

## 📊 Monitoring & Reports

### Application Tracking
- All applications are logged in `applied_jobs.json`
- Detailed logs in `job_bot.log`
- Weekly reports generated automatically

### Performance Metrics
- Application success rate
- Job match scores
- Skills gap analysis
- Company application history

## 🔧 Customization

### Adding New Job Boards
1. Create a new class inheriting from `JobApplicationBot`
2. Implement board-specific methods
3. Add to the main application flow

### Custom Form Fillers
1. Extend the `fill_application_form` method
2. Add board-specific form handling
3. Test with different job types

### Advanced Filtering
1. Modify `calculate_job_match_score` method
2. Add custom scoring criteria
3. Implement machine learning models

## ⚠️ Important Notes

### Legal & Ethical Considerations
- **Use responsibly**: Only apply to jobs you're genuinely interested in
- **Respect rate limits**: Don't overwhelm job boards
- **Follow terms of service**: Ensure compliance with platform rules
- **Human oversight**: Review applications before submission

### Best Practices
- **Test thoroughly**: Always test with a small number of applications first
- **Monitor regularly**: Check logs and application status
- **Update regularly**: Keep skills and resume current
- **Be selective**: Focus on quality matches over quantity

## 🛡️ Security

- **Credential Protection**: Store credentials securely
- **Local Processing**: All data processed locally
- **No Data Sharing**: No personal data sent to external services
- **Secure Logging**: Sensitive information excluded from logs

## 📈 Performance Optimization

### Speed Improvements
- Parallel job processing
- Cached resume analysis
- Optimized selectors
- Reduced wait times

### Accuracy Improvements
- Machine learning models
- Better form detection
- Improved text extraction
- Enhanced matching algorithms

## 🐛 Troubleshooting

### Common Issues

1. **Login Failed**
   - Check credentials in config.json
   - Verify Indeed account status
   - Check for CAPTCHA requirements

2. **Application Failed**
   - Review job requirements
   - Check form field selectors
   - Verify resume file path

3. **Bot Detection**
   - Increase delay between actions
   - Use different user agents
   - Implement more human-like behavior

### Debug Mode
```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## ⚖️ Disclaimer

This tool is for educational and personal use only. Users are responsible for ensuring compliance with all applicable laws and terms of service. The authors are not responsible for any misuse or consequences of using this software.

## 🔮 Future Enhancements

- [ ] Support for more job boards (LinkedIn, Glassdoor, etc.)
- [ ] Machine learning-based job matching
- [ ] Automated interview scheduling
- [ ] Integration with ATS systems
- [ ] Mobile app interface
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] Team collaboration features

## 📞 Support

For issues and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the logs for error details

---

**Happy Job Hunting! 🎯**
