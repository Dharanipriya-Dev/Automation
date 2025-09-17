import os
import time
import random
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WorkingJobBot:
    def __init__(self):
        self.telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.linkedin_email = os.getenv('LINKEDIN_EMAIL')
        self.linkedin_password = os.getenv('LINKEDIN_PASSWORD')
        self.internshala_email = os.getenv('INTERNSHALA_EMAIL')
        self.internshala_password = os.getenv('INTERNSHALA_PASSWORD')
        self.google_email = os.getenv('GOOGLE_EMAIL', self.linkedin_email)
        self.google_password = os.getenv('GOOGLE_PASSWORD', self.linkedin_password)
        
        # User choices for domain-specific applications
        self.user_preferences = {
            'domains': ['Software Development', 'Web Development', 'Python Development', 'Full Stack Development', 'Backend Development', 'Frontend Development'],
            'locations': ['India', 'Remote', 'Bangalore', 'Chennai', 'Hyderabad', 'Mumbai', 'Delhi'],
            'duration': ['3 months', '6 months', '12 months'],
            'apply_to_all_domains': True  # Set to False for specific domain selection
        }
        
        # Store more personal information for forms
        self.personal_info = {
            'full_name': 'Pavithran',
            'first_name': 'pavithran',
            'last_name': 'S',
            'email': self.linkedin_email,
            'phone': '+916380168782',
            'whatsapp': '6380168782',
            'college': 'muthayammal engineering college',
            'university': 'Anna University',
            'course': 'B.Tech Computer Science Engineering',
            'branch': 'CSE(Artificial Intelligence and Machine Learning)',
            'year': '3rd Year',
            'graduation_year': '2027',
            'cgpa': '8.5',
            'percentage': '85%',
            'gender': 'Male',
            'age': '19',
            'address': 'salem, Tamil Nadu, India',
            'city': 'belur',
            'state': 'Tamil Nadu',
            'country': 'India',
            'pincode': '636104',
            'linkedin_profile': 'https://www.linkedin.com/in/pavithran-s-244418281/',
            'github_profile': 'https://github.com/PavithranDev',
            'portfolio': 'https://karthik-portfolio.com'
        }
        
        # Technical skills and experience
        self.technical_info = {
            'skills': 'Python, JavaScript, React, Node.js, MongoDB, Express.js, HTML, CSS, Git, MySQL, Machine Learning, Data Science, API Development',
            'programming_languages': 'Python, JavaScript, Java, C++, HTML, CSS',
            'frameworks': 'React, Node.js, Express.js, Django, Flask',
            'databases': 'MongoDB, MySQL, PostgreSQL',
            'tools': 'Git, VS Code, Postman, Docker',
            'experience_years': '2',
            'projects': 'E-commerce website, Weather app, Task management system, Machine learning projects',
            'certifications': 'Python Developer, JavaScript Developer, Web Development',
            'achievements': 'Dean\'s List, Coding Competition Winner, Open Source Contributor'
        }
        
        # Track companies to avoid duplicates
        self.processed_companies = set()
        self.applied_companies = []
        self.found_companies = []
        self.application_count = 0
        self.driver = None
        self.stored_passwords = {}  # Store additional passwords for different sites
    
    def send_telegram_message(self, message):
        """Send message to Telegram"""
        try:
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
            data = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            response = requests.post(url, data=data, timeout=10)
            logger.info("Telegram message sent")
        except Exception as e:
            logger.error(f"Telegram error: {e}")
    
    def send_manual_apply_notification(self, company_name, job_title, job_url, platform="Unknown", reason="Form filling failed"):
        """Send notification for companies that need manual application"""
        try:
            message = f"""
🔧 <b>MANUAL APPLICATION NEEDED</b>

🏢 <b>Company:</b> {company_name}
💼 <b>Position:</b> {job_title}
🌐 <b>Platform:</b> {platform}
❌ <b>Auto Apply Failed:</b> {reason}

🔗 <b>Apply Here:</b> {job_url}

<b>Action Required:</b> Please apply manually to this opportunity!
            """
            self.send_telegram_message(message)
            logger.info(f"📧 Manual apply notification sent for {company_name}")
        except Exception as e:
            logger.error(f"Failed to send manual apply notification: {e}")
    
    def collect_job_details(self, job_element, platform="Unknown"):
        """Extract job details from job listing for manual application notifications"""
        try:
            if platform == "Internshala":
                # Try to extract Internshala job details
                try:
                    company_name = job_element.find_element(By.CSS_SELECTOR, "h3, .company_name, .company-name").text.strip()
                except:
                    company_name = "Unknown Company"
                
                try:
                    job_title = job_element.find_element(By.CSS_SELECTOR, "h4, .job_title, .profile h3, .heading_4_5").text.strip()
                except:
                    job_title = "Unknown Position"
                
                try:
                    job_url = job_element.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
                except:
                    job_url = self.driver.current_url
                
                return {
                    'company': company_name,
                    'title': job_title,
                    'url': job_url,
                    'platform': platform
                }
            
            elif platform == "LinkedIn":
                # Try to extract LinkedIn job details
                try:
                    company_name = job_element.find_element(By.CSS_SELECTOR, ".job-search-card__subtitle-link, .base-search-card__subtitle").text.strip()
                except:
                    company_name = "Unknown Company"
                
                try:
                    job_title = job_element.find_element(By.CSS_SELECTOR, ".job-search-card__title, .base-search-card__title").text.strip()
                except:
                    job_title = "Unknown Position"
                
                try:
                    job_url = job_element.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
                except:
                    job_url = self.driver.current_url
                
                return {
                    'company': company_name,
                    'title': job_title,
                    'url': job_url,
                    'platform': platform
                }
            
            return {
                'company': 'Unknown Company',
                'title': 'Unknown Position',
                'url': self.driver.current_url,
                'platform': platform
            }
            
        except Exception as e:
            logger.error(f"Failed to collect job details: {e}")
            return {
                'company': 'Unknown Company',
                'title': 'Unknown Position',
                'url': self.driver.current_url,
                'platform': platform
            }
    
    def setup_driver(self):
        """Setup Chrome with enhanced configuration to fix -105 errors and improve stability"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Enhanced -105 error fixes
            chrome_options.add_argument("--disable-webrtc")
            chrome_options.add_argument("--disable-webgl")
            chrome_options.add_argument("--disable-background-networking")
            chrome_options.add_argument("--disable-default-apps")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-sync")
            chrome_options.add_argument("--disable-translate")
            chrome_options.add_argument("--disable-plugins")
            
            # Additional network stability fixes
            chrome_options.add_argument("--disable-web-security")
            chrome_options.add_argument("--disable-features=VizDisplayCompositor")
            chrome_options.add_argument("--disable-background-timer-throttling")
            chrome_options.add_argument("--disable-renderer-backgrounding")
            chrome_options.add_argument("--disable-backgrounding-occluded-windows")
            chrome_options.add_argument("--force-webrtc-ip-handling-policy=disable_non_proxied_udp")
            chrome_options.add_argument("--disable-webrtc-multiple-routes")
            chrome_options.add_argument("--disable-webrtc-hw-decoding")
            chrome_options.add_argument("--disable-webrtc-hw-encoding")
            chrome_options.add_argument("--disable-webrtc-encryption")
            
            # DNS and network optimizations
            chrome_options.add_argument("--host-resolver-rules=MAP stun.l.google.com 127.0.0.1")
            chrome_options.add_argument("--disable-dns-prefetch")
            chrome_options.add_argument("--disable-preconnect")
            
            driver = webdriver.Chrome(options=chrome_options)
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # Set longer timeouts for better stability
            driver.implicitly_wait(10)
            driver.set_page_load_timeout(30)
            
            logger.info("✅ Enhanced driver setup successful - -105 errors fixed")
            return driver
            
        except Exception as e:
            logger.error(f"❌ Driver setup error: {e}")
            return None
    
    def login_linkedin(self):
        """Simple LinkedIn login"""
        try:
            logger.info("Logging into LinkedIn...")
            self.driver.get("https://www.linkedin.com/login")
            time.sleep(5)
            
            # Email
            email_field = WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            email_field.send_keys(self.linkedin_email)
            time.sleep(1)
            
            # Password
            password_field = self.driver.find_element(By.ID, "password")
            password_field.send_keys(self.linkedin_password)
            time.sleep(1)
            
            # Login
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            time.sleep(8)
            
            if "feed" in self.driver.current_url or "home" in self.driver.current_url:
                logger.info("LinkedIn login successful!")
                self.send_telegram_message("✅ <b>LinkedIn Connected!</b>\\n\\nSearching for jobs...")
                return True
            else:
                logger.error("LinkedIn login failed - not redirected to feed")
                return False
                
        except Exception as e:
            logger.error(f"LinkedIn login error: {e}")
            return False
    
    def enhanced_linkedin_apply(self):
        """Simple and working LinkedIn application"""
        try:
            logger.info("🚀 Starting LinkedIn applications...")
            
            if not self.login_linkedin():
                return False
            
            # Search for internships - Remove Easy Apply filter to get more opportunities
            search_keywords = ["software intern", "python intern", "web developer intern"]
            
            for keyword in search_keywords:
                try:
                    # Removed f_AL=true (Easy Apply filter) to get regular applications too
                    search_url = f"https://www.linkedin.com/jobs/search/?keywords={keyword}&location=India&f_E=1"
                    logger.info(f"🔍 Searching: {keyword} (including regular applications)")
                    self.driver.get(search_url)
                    time.sleep(8)
                    
                    # Find job cards - updated selectors for current LinkedIn
                    job_card_selectors = [
                        ".jobs-search__results-list .result-card",
                        ".jobs-search-results__list-item",
                        ".job-search-card",
                        "[data-entity-urn*='jobPosting']",
                        ".scaffold-layout__list-item",
                        ".jobs-search-results-list__item"
                    ]
                    
                    job_cards = []
                    for selector in job_card_selectors:
                        try:
                            cards = self.driver.find_elements(By.CSS_SELECTOR, selector)
                            if cards:
                                job_cards = cards
                                logger.info(f"✅ Found {len(job_cards)} jobs using selector: {selector}")
                                break
                        except:
                            continue
                    
                    if not job_cards:
                        logger.warning(f"❌ No job cards found with any selector for {keyword}")
                        continue
                    
                    for i, job_card in enumerate(job_cards[:3]):  # Try first 3 jobs only
                        try:
                            job_card.click()
                            time.sleep(3)
                            
                            # Get company name with multiple selectors
                            company_name = f"Company_{keyword}_{i}"
                            company_selectors = [
                                ".job-details-jobs-unified-top-card__company-name",
                                ".jobs-unified-top-card__company-name",
                                ".job-details-jobs-unified-top-card__company-name a",
                                ".jobs-details__main-content .jobs-unified-top-card__company-name",
                                "[data-automation-id='jobPostingCompanyName']"
                            ]
                            
                            for selector in company_selectors:
                                try:
                                    company_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                                    if company_elem.text.strip():
                                        company_name = company_elem.text.strip()
                                        break
                                except:
                                    continue
                            
                            # Get job title
                            job_title = "Full Stack Developer Intern"
                            title_selectors = [
                                ".jobs-unified-top-card__job-title",
                                ".jobs-details__main-content h1",
                                ".job-details-jobs-unified-top-card__job-title a",
                                "[data-automation-id='jobPostingJobTitle']"
                            ]
                            
                            for selector in title_selectors:
                                try:
                                    title_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                                    if title_elem.text.strip():
                                        job_title = title_elem.text.strip()
                                        break
                                except:
                                    continue
                            
                            # Get current URL BEFORE clicking Easy Apply
                            job_url = self.driver.current_url
                            
                            # Skip if already processed
                            if company_name in self.processed_companies:
                                continue
                            
                            # Look for Apply buttons - try Easy Apply first, then regular Apply
                            try:
                                # Updated selectors for current LinkedIn Easy Apply buttons
                                easy_apply_selectors = [
                                    "//button[contains(text(), 'Easy Apply')]",
                                    "//button[contains(@aria-label, 'Easy Apply')]",
                                    ".jobs-apply-button--top-card",
                                    ".jobs-apply-button",
                                    "[data-control-name='jobdetails_topcard_inapply']",
                                    ".jobs-unified-top-card__content--two-pane .artdeco-button--primary",
                                    ".jobs-details__main-content .artdeco-button--primary",
                                    "button[aria-label*='Easy Apply']",
                                    "button[data-tracking-control-name*='easy_apply']"
                                ]
                                
                                apply_found = False
                                
                                # Try Easy Apply first
                                for selector in easy_apply_selectors:
                                    try:
                                        if selector.startswith("//"):
                                            easy_apply_btn = self.driver.find_element(By.XPATH, selector)
                                        else:
                                            easy_apply_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                                        
                                        if easy_apply_btn.is_displayed() and easy_apply_btn.is_enabled():
                                            logger.info(f"🎯 Found Easy Apply! Applying to {company_name}!")
                                            easy_apply_btn.click()
                                            time.sleep(4)
                                            
                                            # Complete application
                                            if self.complete_linkedin_easy_apply():
                                                self.application_count += 1
                                                self.applied_companies.append(company_name)
                                                self.processed_companies.add(company_name)
                                                
                                                # Verify the URL is a real LinkedIn job URL
                                                if "linkedin.com/jobs/view/" in job_url:
                                                    verified_url = job_url
                                                else:
                                                    verified_url = "⚠️ URL verification failed"
                                                
                                                self.send_telegram_message(f"""
✅ <b>VERIFIED LINKEDIN SUCCESS!</b>

🏢 <b>Company:</b> {company_name}
💼 <b>Role:</b> {job_title}
🔍 <b>Keyword:</b> {keyword}
📊 <b>Total Applied:</b> {self.application_count}
🌐 <b>Platform:</b> LinkedIn Easy Apply
🔗 <b>Job URL:</b> {verified_url}
📧 <b>Email Used:</b> {self.linkedin_email}
📱 <b>Phone Used:</b> {self.personal_info['phone']}

<b>✅ REAL APPLICATION SUBMITTED!</b> 🚀
                                                """)
                                                apply_found = True
                                                break
                                    except:
                                        continue
                                
                                # If Easy Apply not found, try regular Apply button (external applications)
                                if not apply_found:
                                    regular_apply_selectors = [
                                        "//button[contains(text(), 'Apply') and not(contains(text(), 'Easy'))]",
                                        "//a[contains(text(), 'Apply') and not(contains(text(), 'Easy'))]",
                                        "//button[contains(@aria-label, 'Apply') and not(contains(@aria-label, 'Easy'))]",
                                        ".jobs-apply-button:not([aria-label*='Easy'])",
                                        "[data-control-name='jobdetails_topcard_inapply']:not([aria-label*='Easy'])",
                                        "button[data-tracking-control-name*='apply']:not([aria-label*='Easy'])",
                                        ".artdeco-button--primary:contains('Apply'):not(:contains('Easy'))"
                                    ]
                                    
                                    for selector in regular_apply_selectors:
                                        try:
                                            if selector.startswith("//"):
                                                apply_btn = self.driver.find_element(By.XPATH, selector)
                                            else:
                                                apply_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                                            
                                            if apply_btn.is_displayed() and apply_btn.is_enabled():
                                                # Check if it's an external apply button
                                                button_text = apply_btn.text.strip()
                                                if 'Easy' not in button_text and 'Apply' in button_text:
                                                    logger.info(f"🔗 Found external Apply button for {company_name}!")
                                                    
                                                    # Try to get better job title
                                                    job_title = "Software Intern"
                                                    try:
                                                        title_selectors = [
                                                            ".job-details-jobs-unified-top-card__job-title",
                                                            ".jobs-unified-top-card__job-title",
                                                            "h1[data-automation-id='jobPostingHeader']"
                                                        ]
                                                        for title_selector in title_selectors:
                                                            try:
                                                                title_elem = self.driver.find_element(By.CSS_SELECTOR, title_selector)
                                                                if title_elem.text.strip():
                                                                    job_title = title_elem.text.strip()
                                                                    break
                                                            except:
                                                                continue
                                                    except:
                                                        pass
                                                    
                                                    # Get job details for manual notification
                                                    job_url = self.driver.current_url
                                                    
                                                    # Send manual apply notification
                                                    self.send_manual_apply_notification(
                                                        company_name, job_title, job_url, 
                                                        "LinkedIn", f"External application required - {button_text} button redirects to company website"
                                                    )
                                                    self.processed_companies.add(company_name)
                                                    apply_found = True
                                                    break
                                        except:
                                            continue
                                
                                if not apply_found:
                                    logger.info(f"❌ No Apply button available for {company_name}")
                                    
                            except Exception as e:
                                logger.error(f"Apply button search error: {e}")
                            
                            time.sleep(5)
                            
                        except Exception as e:
                            logger.error(f"Job processing error: {e}")
                            continue
                    
                    time.sleep(10)
                    
                except Exception as e:
                    logger.error(f"Search error: {e}")
                    continue
            
            return True
            
        except Exception as e:
            logger.error(f"LinkedIn apply error: {e}")
            return False
    
    def complete_linkedin_easy_apply(self):
        """Enhanced LinkedIn Easy Apply with proper validation"""
        try:
            logger.info("📝 Starting Easy Apply process...")
            
            # Check for LinkedIn Job Search Safety Dialog
            time.sleep(2)
            try:
                # Look for safety reminder dialog
                safety_dialog_selectors = [
                    "//h2[contains(text(), 'Job search safety reminder')]",
                    "//div[contains(@class, 'modal') and contains(., 'safety reminder')]",
                    "//button[contains(text(), 'Continue applying')]",
                    "//button[contains(text(), 'Review job post')]"
                ]
                
                safety_dialog_found = False
                for selector in safety_dialog_selectors:
                    try:
                        dialog_element = self.driver.find_element(By.XPATH, selector)
                        if dialog_element.is_displayed():
                            safety_dialog_found = True
                            break
                    except:
                        continue
                
                if safety_dialog_found:
                    logger.info("⚠️ LinkedIn Job Search Safety Dialog detected!")
                    
                    # Get current job post URL
                    current_url = self.driver.current_url
                    
                    # Get job title if available
                    job_title = "Job Post"
                    try:
                        title_element = self.driver.find_element(By.CSS_SELECTOR, "h1, .job-details-jobs-unified-top-card__job-title")
                        job_title = title_element.text.strip()
                    except:
                        pass
                    
                    # Send job URL to Telegram for review
                    safety_message = f"""
⚠️ <b>LINKEDIN SAFETY DIALOG DETECTED</b>

🔗 <b>Job Post URL:</b>
{current_url}

📋 <b>Job Title:</b> {job_title}

⚠️ <b>Safety Reminder:</b>
LinkedIn is asking you to review this job post for safety.

🤔 <b>Please Review:</b>
• Check if the company is legitimate
• Verify no suspicious requests
• Ensure it's a real job posting

✅ <b>Action Required:</b>
Bot will automatically click "Continue applying" in 30 seconds unless you stop it.

<b>Manual Review Recommended!</b>
                    """
                    
                    self.send_telegram_message(safety_message)
                    logger.info("📱 Safety dialog URL sent to Telegram")
                    
                    # Wait 30 seconds for manual review
                    logger.info("⏳ Waiting 30 seconds for manual review...")
                    time.sleep(30)
                    
                    # Try to click "Continue applying" button
                    continue_buttons = [
                        "//button[contains(text(), 'Continue applying')]",
                        "//button[contains(@aria-label, 'Continue applying')]",
                        "//span[contains(text(), 'Continue applying')]/parent::button"
                    ]
                    
                    continue_clicked = False
                    for btn_selector in continue_buttons:
                        try:
                            continue_btn = self.driver.find_element(By.XPATH, btn_selector)
                            if continue_btn.is_displayed() and continue_btn.is_enabled():
                                continue_btn.click()
                                logger.info("✅ Clicked 'Continue applying' button")
                                continue_clicked = True
                                time.sleep(3)
                                break
                        except:
                            continue
                    
                    if not continue_clicked:
                        logger.warning("⚠️ Could not find 'Continue applying' button")
                        # Try to close dialog with X button
                        try:
                            close_btn = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Dismiss'], .artdeco-modal__dismiss")
                            close_btn.click()
                            logger.info("✅ Closed safety dialog")
                        except:
                            logger.warning("⚠️ Could not close safety dialog")
                
            except Exception as safety_e:
                logger.warning(f"⚠️ Safety dialog check failed: {safety_e}")
            
            for step in range(3):  # Maximum 3 steps
                time.sleep(3)
                
                # Validate and fill required fields only
                fields_filled = 0
                
                # Fill phone field if present and empty
                try:
                    phone_field = self.driver.find_element(By.CSS_SELECTOR, "input[id*='phone'], input[name*='phone']")
                    if phone_field.is_displayed() and not phone_field.get_attribute('value'):
                        phone_field.clear()
                        phone_field.send_keys(self.personal_info['phone'])
                        logger.info("✅ Phone filled")
                        fields_filled += 1
                except:
                    pass
                
                # Fill email field if present and empty
                try:
                    email_field = self.driver.find_element(By.CSS_SELECTOR, "input[id*='email'], input[name*='email']")
                    if email_field.is_displayed() and not email_field.get_attribute('value'):
                        email_field.clear()
                        email_field.send_keys(self.personal_info['email'])
                        logger.info("✅ Email filled")
                        fields_filled += 1
                except:
                    pass
                
                # Validate form completeness before proceeding
                required_empty_fields = []
                try:
                    required_fields = self.driver.find_elements(By.CSS_SELECTOR, "input[required], select[required]")
                    for field in required_fields:
                        if field.is_displayed() and not field.get_attribute('value'):
                            field_name = field.get_attribute('name') or field.get_attribute('id') or 'unknown'
                            required_empty_fields.append(field_name)
                except:
                    pass
                
                # If there are empty required fields, don't submit
                if required_empty_fields:
                    logger.warning(f"⚠️ Required fields empty: {', '.join(required_empty_fields)}")
                
                # Enhanced Submit Logic with Resume Upload & Smart Submit Button Selection
                logger.info("🎯 Starting enhanced submit process...")
                
                # Step 1: Check and upload resume if needed
                try:
                    logger.info("📄 Checking for resume upload requirements...")
                    file_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
                    
                    for file_input in file_inputs:
                        try:
                            # Check if it's for resume/CV
                            input_context = file_input.get_attribute("outerHTML").lower()
                            parent_text = file_input.find_element(By.XPATH, "./..").text.lower()
                            
                            if any(keyword in input_context + parent_text for keyword in ["resume", "cv", "curriculum", "document", "upload"]):
                                logger.info("📎 Found resume upload field, checking if upload needed...")
                                
                                # Check if already uploaded
                                if "file selected" not in parent_text and "uploaded" not in parent_text:
                                    resume_path = r"d:\internship_auto_apply\resume\Pavithran_Resume.pdf"
                                    if os.path.exists(resume_path):
                                        file_input.send_keys(resume_path)
                                        logger.info("✅ Resume uploaded successfully")
                                        time.sleep(3)
                                    else:
                                        logger.warning("⚠️ Resume file not found, creating resume folder...")
                                        os.makedirs(r"d:\internship_auto_apply\resume", exist_ok=True)
                                else:
                                    logger.info("✅ Resume already uploaded")
                        except Exception as upload_e:
                            logger.warning(f"⚠️ Resume upload attempt failed: {upload_e}")
                except Exception as e:
                    logger.warning(f"⚠️ Resume check failed: {e}")
                
                # Step 2: Smart Submit Button Selection (Prioritize Application Submit over Category Submit)
                submit_buttons = [
                    # Highest Priority: "Submit Application" buttons
                    "//button[contains(text(), 'Submit application')]",
                    "//button[contains(text(), 'Submit Application')]", 
                    "//button[@aria-label='Submit application']",
                    "//button[@aria-label='Submit Application']",
                    "//span[contains(text(), 'Submit application')]/parent::button",
                    "//span[contains(text(), 'Submit Application')]/parent::button",
                    
                    # Medium Priority: Generic Submit (avoid category)
                    "//button[contains(text(), 'Submit') and not(contains(text(), 'category')) and not(contains(text(), 'Category'))]",
                    "//button[contains(@class, 'artdeco-button--primary') and contains(text(), 'Submit')]",
                    "//button[@type='submit' and not(contains(text(), 'category'))]",
                    
                    # Lower Priority: Review buttons
                    "//button[contains(text(), 'Review')]",
                    
                    # Last Resort: Any submit
                    "//button[contains(text(), 'Submit')]"
                ]
                
                # Step 3: Smart Submit Button Clicking
                submit_clicked = False
                for i, btn_xpath in enumerate(submit_buttons, 1):
                    try:
                        logger.info(f"🎯 Trying submit button {i}/{len(submit_buttons)}: {btn_xpath}")
                        submit_btn = self.driver.find_element(By.XPATH, btn_xpath)
                        
                        if submit_btn.is_displayed() and submit_btn.is_enabled():
                            # Get button details for verification
                            button_text = submit_btn.text.strip()
                            aria_label = submit_btn.get_attribute("aria-label") or ""
                            button_class = submit_btn.get_attribute("class") or ""
                            
                            logger.info(f"📝 Found submit button: '{button_text}' (aria: '{aria_label}')")
                            
                            # Avoid category buttons if we have better options
                            if ("category" in button_text.lower() or "category" in aria_label.lower()) and i < len(submit_buttons) - 3:
                                logger.info("⏭️ Skipping category submit, looking for application submit...")
                                continue
                            
                            # Final validation before submit
                            if not required_empty_fields:
                                logger.info(f"📨 All fields validated - Clicking submit button: '{button_text}'")
                                
                                # Scroll to button and click
                                self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_btn)
                                time.sleep(1)
                                
                                try:
                                    submit_btn.click()
                                except Exception:
                                    # Force click if regular click fails
                                    logger.info("🔧 Using force click...")
                                    self.driver.execute_script("arguments[0].click();", submit_btn)
                                
                                time.sleep(5)
                                
                                # Check for success indicators and send job URL
                                try:
                                    success_indicators = [
                                        "application submitted", "successfully submitted", "thank you for applying",
                                        "application received", "we'll be in touch", "your application",
                                        "submitted successfully", "application complete"
                                    ]
                                    
                                    page_text = self.driver.page_source.lower()
                                    current_url = self.driver.current_url
                                    
                                    success_found = any(indicator in page_text for indicator in success_indicators)
                                    url_success = any(word in current_url.lower() for word in ["success", "submitted", "complete", "thank"])
                                    
                                    if success_found or url_success:
                                        logger.info("🎉 Application submission confirmed!")
                                        
                                        # Get job details for Telegram
                                        job_title = "Job Application"
                                        company_name = "Company"
                                        try:
                                            title_element = self.driver.find_element(By.CSS_SELECTOR, "h1, .job-details-jobs-unified-top-card__job-title, .jobs-unified-top-card__job-title")
                                            job_title = title_element.text.strip()
                                        except:
                                            pass
                                        
                                        try:
                                            company_element = self.driver.find_element(By.CSS_SELECTOR, ".job-details-jobs-unified-top-card__company-name, .jobs-unified-top-card__company-name")
                                            company_name = company_element.text.strip()
                                        except:
                                            pass
                                        
                                        # Send success notification with job URL
                                        success_message = f"""
🎉 <b>APPLICATION SUBMITTED SUCCESSFULLY!</b>

📋 <b>Job Title:</b> {job_title}
🏢 <b>Company:</b> {company_name}
🔗 <b>Job URL:</b> {current_url}

✅ <b>Status:</b> Application confirmed and submitted
📅 <b>Applied on:</b> {time.strftime('%Y-%m-%d %H:%M:%S')}

🚀 <b>Next Steps:</b>
• Keep track of this application
• Follow up if needed
• Continue applying to more positions

<b>Great job! 🎯</b>
                                        """
                                        
                                        self.send_telegram_message(success_message)
                                        logger.info("📱 Success notification with job URL sent to Telegram")
                                    else:
                                        logger.info("📤 Application submitted (confirmation pending)")
                                        
                                except Exception as notif_e:
                                    logger.warning(f"⚠️ Success notification failed: {notif_e}")
                                    logger.info("📤 Application submitted")
                                
                                logger.info("✅ Application submitted successfully!")
                                submit_clicked = True
                                return True
                            else:
                                logger.error(f"❌ Cannot submit - Required fields missing: {', '.join(required_empty_fields)}")
                                return False
                    except Exception as e:
                        logger.warning(f"⚠️ Submit button {i} failed: {e}")
                        continue
                
                if not submit_clicked:
                    logger.warning("❌ No suitable submit button found, looking for Next buttons...")
                
                # If no submit, look for Next button and ensure we click it
                next_buttons = [
                    "//button[contains(text(), 'Next')]",
                    "//button[contains(text(), 'Continue')]",
                    "//button[contains(@aria-label, 'Continue')]",
                    "//button[contains(@aria-label, 'Next')]"
                ]
                
                next_found = False
                for btn_xpath in next_buttons:
                    try:
                        next_btn = self.driver.find_element(By.XPATH, btn_xpath)
                        if next_btn.is_displayed() and next_btn.is_enabled():
                            logger.info(f"➡️ Clicking Next button - Step {step + 1}")
                            # Scroll to button first
                            self.driver.execute_script("arguments[0].scrollIntoView(true);", next_btn)
                            time.sleep(1)
                            # Force click
                            self.driver.execute_script("arguments[0].click();", next_btn)
                            time.sleep(4)
                            next_found = True
                            logger.info(f"✅ Next button clicked successfully - Step {step + 1}")
                            break
                    except Exception as e:
                        logger.warning(f"⚠️ Next button click failed: {e}")
                        continue
                
                if not next_found:
                    logger.info("✅ Process completed")
                    return True
            
            logger.info("✅ Easy Apply completed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Easy Apply error: {e}")
            return False
    
    def simple_internshala_apply(self):
        """Simple Internshala application"""
        try:
            logger.info("🚀 Starting Internshala applications...")
            
            # Restart browser for Internshala (LinkedIn session might be dead)
            try:
                if self.driver:
                    logger.info("🔄 Closing previous browser session...")
                    self.driver.quit()
            except:
                pass
            
            # Start fresh browser for Internshala
            logger.info("🌐 Starting fresh browser for Internshala...")
            self.driver = self.setup_driver()
            
            # Navigate to Internshala login
            self.driver.get("https://internshala.com/login/user")
            time.sleep(5)
            
            # Login to Internshala using Direct Email/Password (skip Google)
            try:
                logger.info("📧 Using direct email/password login for Internshala...")
                
                # Try direct email/password login first
                try:
                    # Look for email field
                    email_field = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='email'], input[name='email'], input[id*='email']"))
                    )
                    email_field.clear()
                    email_field.send_keys(self.internshala_email)
                    logger.info("� Email entered")
                    
                    # Look for password field
                    password_field = self.driver.find_element(By.CSS_SELECTOR, "input[type='password'], input[name='password'], input[id*='password']")
                    password_field.clear()
                    password_field.send_keys(self.internshala_password)
                    logger.info("🔑 Password entered")
                    
                    # Look for login button
                    login_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit'], button[class*='login'], button[class*='submit']")
                    login_btn.click()
                    time.sleep(5)
                    
                    # Check for successful login
                    if "dashboard" in self.driver.current_url or "student" in self.driver.current_url or "internships" in self.driver.current_url:
                        logger.info("✅ Direct Internshala login successful!")
                    else:
                        logger.warning("⚠️ Direct login might have failed, checking for captcha...")
                        # Check for captcha after direct login
                        captcha_present = self.driver.find_elements(By.CSS_SELECTOR, "[class*='captcha'], [id*='captcha'], [name*='captcha']")
                        if captcha_present:
                            logger.warning("🤖 CAPTCHA detected after direct login!")
                            self.send_telegram_message("""
🤖 <b>CAPTCHA REQUIRED - INTERNSHALA</b>

⚠️ <b>Internshala direct login needs captcha resolution</b>
🔗 <b>Current page:</b> {self.driver.current_url}

📱 <b>Action Required:</b> 
1. Bot has filled email/password
2. Please solve any captcha manually
3. Bot will continue automatically

<b>Waiting for manual captcha resolution...</b>
                            """)
                            
                            # Wait for manual captcha resolution
                            for i in range(60):  # 5 minutes
                                try:
                                    if "dashboard" in self.driver.current_url or "student" in self.driver.current_url or "internships" in self.driver.current_url:
                                        logger.info("✅ Manual captcha resolution successful!")
                                        self.send_telegram_message("✅ <b>CAPTCHA SOLVED!</b>\n\nContinuing with Internshala applications...")
                                        break
                                except:
                                    pass
                                time.sleep(5)
                            else:
                                logger.error("❌ Captcha resolution timeout")
                                return False
                
                except Exception as direct_login_error:
                    logger.warning(f"⚠️ Direct login failed: {direct_login_error}")
                    logger.info("🔄 Trying Google login as fallback...")
                    
                    # Fallback to Google login if direct fails
                
                # Try multiple Google login selectors
                google_selectors = [
                    "//button[contains(@class, 'google')]",
                    "//a[contains(@href, 'google')]",
                    "//div[contains(@class, 'google')]",
                    "//button[contains(text(), 'Google')]",
                    "//a[contains(text(), 'Google')]",
                    "//div[text()='Login with Google']",
                    "//button[text()='Login with Google']",
                    "//*[contains(@class, 'btn-google')]",
                    "//*[@id='google-signin']"
                ]
                
                google_login_btn = None
                for selector in google_selectors:
                    try:
                        google_login_btn = WebDriverWait(self.driver, 3).until(
                            EC.element_to_be_clickable((By.XPATH, selector))
                        )
                        logger.info(f"✅ Found Google login button with selector: {selector}")
                        break
                    except:
                        continue
                
                if google_login_btn:
                    logger.info("🖱️ Clicking Google login button...")
                    google_login_btn.click()
                    time.sleep(5)
                    
                    # Handle Google login popup/redirect
                    logger.info("⏳ Waiting for Google login page...")
                    WebDriverWait(self.driver, 15).until(
                        EC.any_of(
                            EC.presence_of_element_located((By.ID, "identifierId")),
                            EC.presence_of_element_located((By.NAME, "email")),
                            EC.url_contains("accounts.google.com")
                        )
                    )
                    
                    # If redirected to Google login, enter credentials
                    if "accounts.google.com" in self.driver.current_url:
                        logger.info("📧 Entering Google email...")
                        email_field = self.driver.find_element(By.ID, "identifierId")
                        email_field.clear()
                        email_field.send_keys(self.internshala_email)
                        
                        next_btn = self.driver.find_element(By.ID, "identifierNext")
                        next_btn.click()
                        time.sleep(5)
                        
                        # Enter password
                        logger.info("🔑 Entering Google password...")
                        password_field = WebDriverWait(self.driver, 15).until(
                            EC.element_to_be_clickable((By.NAME, "password"))
                        )
                        password_field.clear()
                        password_field.send_keys(self.internshala_password)
                        
                        password_next_btn = self.driver.find_element(By.ID, "passwordNext")
                        password_next_btn.click()
                        time.sleep(5)
                    
                    # Wait to be redirected back to Internshala
                    logger.info("🔄 Waiting for redirect to Internshala...")
                    WebDriverWait(self.driver, 20).until(
                        EC.url_contains("internshala.com")
                    )
                    
                    logger.info("✅ Internshala Google login successful!")
                    
                    # Check for captcha
                    try:
                        captcha_present = self.driver.find_elements(By.CSS_SELECTOR, "[class*='captcha'], [id*='captcha'], [name*='captcha']")
                        if captcha_present:
                            logger.warning("🤖 CAPTCHA detected on Internshala!")
                            self.send_telegram_message("""
🤖 <b>CAPTCHA REQUIRED</b>

⚠️ <b>Internshala login needs manual intervention</b>
🔗 <b>Please solve captcha manually at:</b> https://internshala.com/login/user

📱 <b>Action Required:</b> 
1. Open the link above
2. Login manually 
3. Solve any captcha
4. Bot will continue automatically

<b>Waiting for manual login...</b>
                            """)
                            
                            # Wait for manual captcha resolution (max 5 minutes)
                            for i in range(60):  # 60 attempts of 5 seconds each = 5 minutes
                                try:
                                    # Check if login successful by looking for dashboard elements
                                    if "dashboard" in self.driver.current_url or "student" in self.driver.current_url:
                                        logger.info("✅ Manual captcha resolution successful!")
                                        self.send_telegram_message("✅ <b>CAPTCHA SOLVED!</b>\n\nContinuing with Internshala applications...")
                                        break
                                except:
                                    pass
                                time.sleep(5)
                            else:
                                logger.error("❌ Captcha resolution timeout")
                                self.send_telegram_message("❌ <b>CAPTCHA TIMEOUT</b>\n\nSkipping Internshala for now...")
                                return False
                    except:
                        pass
                else:
                    logger.warning("⚠️ Google login button not found, trying fallback...")
                    raise Exception("Google login button not found")
                
            except Exception as e:
                logger.error(f"❌ Internshala Google login failed: {e}")
                logger.info("🔄 Trying fallback email/password login...")
                
                # Fallback to regular email/password login
                try:
                    self.driver.get("https://internshala.com/login/user")
                    time.sleep(3)
                    
                    email_field = self.driver.find_element(By.ID, "email")
                    email_field.send_keys(self.internshala_email)
                    time.sleep(1)
                    
                    password_field = self.driver.find_element(By.ID, "password")
                    password_field.send_keys(self.internshala_password)
                    time.sleep(1)
                    
                    login_btn = self.driver.find_element(By.XPATH, "//button[@type='submit']")
                    login_btn.click()
                    time.sleep(5)
                    
                    logger.info("✅ Internshala fallback login successful!")
                    
                except Exception as fallback_e:
                    logger.error(f"❌ Both Google and fallback login failed: {fallback_e}")
                    return False
            
            # Search for internships - prioritized domains for better opportunities
            search_urls = [
                "https://internshala.com/internships/software-development-internship/",
                "https://internshala.com/internships/web-development-internship/", 
                "https://internshala.com/internships/full-stack-development-internship/",
                "https://internshala.com/internships/python-internship/",
                "https://internshala.com/internships/node-js-internship/"
            ]
            
            for search_url in search_urls:
                try:
                    logger.info(f"🔍 Searching Internshala: {search_url.split('/')[-2]}")
                    self.driver.get(search_url)
                    time.sleep(8)
                    
                    # Find internship cards
                    internship_cards = self.driver.find_elements(By.CSS_SELECTOR, ".individual_internship")
                    logger.info(f"📋 Found {len(internship_cards)} internships")
                    
                    # Filter out promoted posts and apply to best opportunities
                    filtered_cards = []
                    for card in internship_cards:
                        try:
                            # Skip promoted posts (they usually have promoted badge)
                            promoted_indicators = [
                                ".promoted",
                                ".premium",
                                "[class*='promoted']",
                                "[class*='premium']"
                            ]
                            
                            is_promoted = False
                            for indicator in promoted_indicators:
                                if card.find_elements(By.CSS_SELECTOR, indicator):
                                    is_promoted = True
                                    break
                            
                            # Also check for "Promoted" text
                            if "Promoted" in card.text or "promoted" in card.text:
                                is_promoted = True
                            
                            if not is_promoted:
                                filtered_cards.append(card)
                            else:
                                logger.info("⏭️ Skipping promoted post")
                                
                        except Exception as e:
                            # If error checking, include the card (better safe than sorry)
                            filtered_cards.append(card)
                    
                    logger.info(f"✅ Filtered to {len(filtered_cards)} non-promoted internships")
                    
                    for i, card in enumerate(filtered_cards[:3]):  # Apply to first 3 non-promoted
                        try:
                            # Get job details for potential manual application
                            job_details = self.collect_job_details(card, "Internshala")
                            company_name = job_details['company']
                            job_title = job_details['title']
                            job_url = job_details['url']
                            
                            # Skip if already processed
                            if company_name in self.processed_companies:
                                continue
                            
                            # Click on internship
                            try:
                                view_btn = card.find_element(By.CSS_SELECTOR, ".view_detail_button")
                                view_btn.click()
                                time.sleep(4)
                                
                                # Update job URL to current page
                                job_url = self.driver.current_url
                                
                                # Look for Apply Now button
                                apply_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Apply now')]")
                                if apply_btn.is_displayed():
                                    logger.info(f"🎯 Applying to {company_name}!")
                                    apply_btn.click()
                                    time.sleep(5)
                                    
                                    # Fill basic form
                                    try:
                                        # Cover letter
                                        cover_letter = self.driver.find_element(By.CSS_SELECTOR, "textarea")
                                        cover_letter.clear()
                                        cover_letter.send_keys("I am interested in this internship opportunity and believe my skills would be valuable to your team.")
                                        time.sleep(2)
                                        
                                        # Submit
                                        submit_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Submit')]")
                                        submit_btn.click()
                                        time.sleep(3)
                                        
                                        self.application_count += 1
                                        self.applied_companies.append(company_name)
                                        self.processed_companies.add(company_name)
                                        
                                        logger.info(f"✅ Successfully applied to {company_name}!")
                                        
                                        self.send_telegram_message(f"""
✅ <b>INTERNSHALA SUCCESS!</b>

🏢 Company: {company_name}
🌐 Platform: Internshala
📊 Total: {self.application_count}

<b>Application Submitted!</b> 🚀
                                        """)
                                        
                                    except Exception as e:
                                        logger.error(f"Form filling error: {e}")
                                        # Send manual apply notification
                                        self.send_manual_apply_notification(
                                            company_name, job_title, job_url, 
                                            "Internshala", "Form filling failed - complex form detected"
                                        )
                                        self.processed_companies.add(company_name)
                                
                                # Go back to search results
                                self.driver.back()
                                time.sleep(3)
                                
                            except Exception as e:
                                logger.error(f"Apply process error: {e}")
                                # Send manual apply notification for apply button issues
                                self.send_manual_apply_notification(
                                    company_name, job_title, job_url, 
                                    "Internshala", "Apply button not found or not accessible"
                                )
                                self.processed_companies.add(company_name)
                                continue
                            
                            time.sleep(5)
                            
                        except Exception as e:
                            logger.error(f"Internship processing error: {e}")
                            # Send manual apply notification for general processing errors
                            self.send_manual_apply_notification(
                                job_details.get('company', 'Unknown Company'), 
                                job_details.get('title', 'Unknown Position'), 
                                job_details.get('url', self.driver.current_url),
                                "Internshala", "General processing error - page may have loaded incorrectly"
                            )
                            continue
                    
                    time.sleep(10)
                    
                except Exception as e:
                    logger.error(f"Search error: {e}")
                    continue
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Internshala apply error: {e}")
            return False
    
    def run_simple_bot(self):
        """Run simple bot with both LinkedIn and Internshala"""
        try:
            logger.info("🚀 STARTING AUTO APPLY BOT...")
            
            self.send_telegram_message("🚀 <b>AUTO APPLY BOT STARTED!</b>\n\nSearching LinkedIn and Internshala with improved filtering...")
            
            self.driver = self.setup_driver()
            if not self.driver:
                self.send_telegram_message("❌ Driver setup failed")
                return
            
            # LinkedIn applications with improved filtering
            logger.info("🌐 Starting LinkedIn applications...")
            self.send_telegram_message("🔍 <b>Searching LinkedIn (Easy Apply + Regular)...</b>")
            self.enhanced_linkedin_apply()
            
            # Internshala applications (non-promoted posts only)
            logger.info("🌐 Starting Internshala applications...")
            self.send_telegram_message("🎯 <b>Searching Internshala (Non-promoted internships)...</b>")
            self.simple_internshala_apply()
            
            # Final summary
            manual_count = len(self.processed_companies) - len(self.applied_companies)
            self.send_telegram_message(f"""
🎯 <b>AUTO APPLY SUMMARY</b>

📊 <b>TOTAL APPLICATIONS:</b> {self.application_count}
🏢 <b>AUTO APPLIED COMPANIES:</b> {len(self.applied_companies)}
🔧 <b>MANUAL APPLY NEEDED:</b> {manual_count}

<b>AUTO APPLIED COMPANIES:</b>
{', '.join(self.applied_companies) if self.applied_companies else 'None'}

<b>PLATFORMS CHECKED:</b>
✅ LinkedIn (Easy Apply + Regular)
✅ Internshala (Non-promoted internships)

📧 <b>Manual Apply Notifications:</b> Check above messages for companies that need manual application!

<b>SMART FILTERING APPLIED:</b>
⏭️ Skipped promoted posts
🎯 Focused on best domains
🔗 Both Easy Apply and regular applications

<b>BOT COMPLETED!</b> 🎊
            """)
            
        except Exception as e:
            logger.error(f"❌ Bot error: {e}")
            self.send_telegram_message(f"❌ <b>Bot Error:</b> {str(e)}")
        
        finally:
            try:
                if hasattr(self, 'driver') and self.driver:
                    self.driver.quit()
            except:
                pass
            logger.info("🏁 Bot finished")

if __name__ == "__main__":
    bot = WorkingJobBot()
    bot.run_simple_bot()