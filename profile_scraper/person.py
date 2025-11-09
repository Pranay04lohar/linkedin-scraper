import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
from .objects import Experience, Education, Scraper, Interest, Accomplishment, Contact
from .anti_detection import (
    setup_chrome_options,
    get_random_user_agent,
    random_delay,
    random_long_delay,
    ProxyRotator,
    format_proxy,
)
import os
from typing import Optional, List


class Person(Scraper):

    __TOP_CARD = "main"
    __WAIT_FOR_ELEMENT_TIMEOUT = 5

    def __init__(
        self,
        linkedin_url=None,
        name=None,
        about=None,
        experiences=None,
        educations=None,
        interests=None,
        accomplishments=None,
        company=None,
        job_title=None,
        contacts=None,
        driver=None,
        get=True,
        scrape=True,
        close_on_complete=True,
        time_to_wait_after_login=0,
        proxy=None,
        proxies=None,
        user_agent=None,
        use_anti_detection=True,
        headless=False,
        disable_images=False,
        random_delay_min=1.0,
        random_delay_max=3.0,
    ):
        self.linkedin_url = linkedin_url
        self.name = name
        self.about = about or []
        self.experiences = experiences or []
        self.educations = educations or []
        self.interests = interests or []
        self.accomplishments = accomplishments or []
        self.also_viewed_urls = []
        self.contacts = contacts or []
        self.headline = None  # Current headline/title
        
        # Anti-detection settings
        self.use_anti_detection = use_anti_detection
        self.random_delay_min = random_delay_min
        self.random_delay_max = random_delay_max
        
        # Proxy management
        if proxies:
            self.proxy_rotator = ProxyRotator(proxies)
            proxy = self.proxy_rotator.get_next_proxy()
        else:
            self.proxy_rotator = None
        
        if driver is None:
            try:
                if os.getenv("CHROMEDRIVER") == None:
                    driver_path = os.path.join(
                        os.path.dirname(__file__), "drivers/chromedriver"
                    )
                else:
                    driver_path = os.getenv("CHROMEDRIVER")

                # Setup Chrome options with anti-detection features
                if use_anti_detection:
                    chrome_options = setup_chrome_options(
                        proxy=proxy,
                        user_agent=user_agent,
                        headless=headless,
                        disable_images=disable_images,
                    )
                    driver = webdriver.Chrome(driver_path, options=chrome_options)
                else:
                    driver = webdriver.Chrome(driver_path)
            except:
                # Fallback to default Chrome driver
                if use_anti_detection:
                    chrome_options = setup_chrome_options(
                        proxy=proxy,
                        user_agent=user_agent,
                        headless=headless,
                        disable_images=disable_images,
                    )
                    driver = webdriver.Chrome(options=chrome_options)
                else:
                    driver = webdriver.Chrome()

        if get:
            driver.get(linkedin_url)
            # Random delay after page load to mimic human behavior
            if self.use_anti_detection:
                random_delay(self.random_delay_min, self.random_delay_max)

        self.driver = driver

        if scrape:
            self.scrape(close_on_complete)

    def add_about(self, about):
        self.about.append(about)

    def add_experience(self, experience):
        self.experiences.append(experience)

    def add_education(self, education):
        self.educations.append(education)

    def add_interest(self, interest):
        self.interests.append(interest)

    def add_accomplishment(self, accomplishment):
        self.accomplishments.append(accomplishment)

    def add_location(self, location):
        self.location = location

    def add_contact(self, contact):
        self.contacts.append(contact)

    def scrape(self, close_on_complete=True):
        # Reset data before scraping a new profile
        self.name = None
        self.about = None
        self.experiences = []
        self.educations = []
        self.interests = []
        self.accomplishments = []
        self.contacts = []
        self.headline = None
        self.location = None
        
        # Ensure we're on the correct profile URL
        if self.linkedin_url and self.driver.current_url != self.linkedin_url:
            self.driver.get(self.linkedin_url)
            if self.use_anti_detection:
                random_delay(self.random_delay_min, self.random_delay_max)
        
        if self.is_signed_in():
            self.scrape_logged_in(close_on_complete=close_on_complete)
        else:
            print("you are not logged in!")

    def _click_see_more_by_class_name(self, class_name):
        try:
            _ = WebDriverWait(self.driver, self.__WAIT_FOR_ELEMENT_TIMEOUT).until(
                EC.presence_of_element_located((By.CLASS_NAME, class_name))
            )
            div = self.driver.find_element(By.CLASS_NAME, class_name)
            div.find_element(By.TAG_NAME, "button").click()
        except Exception as e:
            pass

    def is_open_to_work(self):
        try:
            return "#OPEN_TO_WORK" in self.driver.find_element(By.CLASS_NAME,"pv-top-card-profile-picture").find_element(By.TAG_NAME,"img").get_attribute("title")
        except:
            return False

    def get_experiences(self):
        url = os.path.join(self.linkedin_url, "details/experience")
        self.driver.get(url)
        # Random delay after page load
        if self.use_anti_detection:
            random_delay(self.random_delay_min, self.random_delay_max)
        self.focus()
        main = self.wait_for_element_to_load(by=By.TAG_NAME, name="main")
        self.scroll_to_half()
        # Random delay after scrolling
        if self.use_anti_detection:
            random_delay(0.5, 1.5)
        self.scroll_to_bottom()
        try:
            main_list = self.wait_for_element_to_load(name="pvs-list__container", base=main)
        except:
            # No experiences found - profile might have no experience section
            print("No experiences found on this profile")
            return
        
        positions_list = main_list.find_elements(By.CLASS_NAME, "pvs-list__paged-list-item")
        if not positions_list:
            # No positions found
            print("No experiences found on this profile")
            return
            
        for position in positions_list:
            try:
                # Try to find the profile component entity, skip if not found
                position = position.find_element(By.CSS_SELECTOR, "div[data-view-name='profile-component-entity']")
            except NoSuchElementException:
                # Skip this position if it doesn't have the expected structure
                continue
            except Exception as e:
                # Skip on any other error
                continue
            
            # Fix: Handle case where more than 2 elements are returned
            try:
                elements = position.find_elements(By.XPATH, "*")
                if len(elements) < 2:
                    continue  # Skip if we don't have enough elements
            except:
                continue
                
            company_logo_elem = elements[0]
            position_details = elements[1]

            # company elem - try to get company LinkedIn URL, but don't skip if not found
            company_linkedin_url = None
            try:
                company_link_elem = company_logo_elem.find_element(By.XPATH,"*")
                company_linkedin_url = company_link_elem.get_attribute("href")
                # If href is empty or None, try to find link in parent
                if not company_linkedin_url:
                    try:
                        company_linkedin_url = company_logo_elem.find_element(By.TAG_NAME, "a").get_attribute("href")
                    except:
                        pass
            except NoSuchElementException:
                # Try alternative ways to find company link
                try:
                    company_linkedin_url = company_logo_elem.find_element(By.TAG_NAME, "a").get_attribute("href")
                except:
                    pass
            # Don't skip if company_linkedin_url is not found - some positions might not have it

            # position details
            position_details_list = position_details.find_elements(By.XPATH,"*")
            position_summary_details = position_details_list[0] if len(position_details_list) > 0 else None
            position_summary_text = position_details_list[1] if len(position_details_list) > 1 else None
            
            if not position_summary_details:
                continue
                
            # Extract position details with better error handling
            try:
                outer_positions = position_summary_details.find_element(By.XPATH,"*").find_elements(By.XPATH,"*")
            except:
                outer_positions = []
            
            # Initialize defaults
            position_title = ""
            company = ""
            work_times = ""
            location = ""
            
            try:
                if len(outer_positions) == 4:
                    position_title = outer_positions[0].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 0 else ""
                    company = outer_positions[1].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 1 else ""
                    work_times = outer_positions[2].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 2 else ""
                    location = outer_positions[3].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 3 else ""
                elif len(outer_positions) == 3:
                    if "·" in outer_positions[2].text:
                        position_title = outer_positions[0].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 0 else ""
                        company = outer_positions[1].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 1 else ""
                        work_times = outer_positions[2].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 2 else ""
                        location = ""
                    else:
                        position_title = ""
                        company = outer_positions[0].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 0 else ""
                        work_times = outer_positions[1].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 1 else ""
                        location = outer_positions[2].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 2 else ""
                elif len(outer_positions) == 2:
                    # Handle case with only 2 elements
                    position_title = outer_positions[0].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 0 else ""
                    company = outer_positions[1].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 1 else ""
                    work_times = ""
                    location = ""
                elif len(outer_positions) == 1:
                    # Handle case with only 1 element
                    company = outer_positions[0].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 0 else ""
                    position_title = ""
                    work_times = ""
                    location = ""
                else:
                    # Try to extract what we can
                    if outer_positions:
                        position_title = outer_positions[0].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 0 else ""
                        company = outer_positions[1].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 1 else ""
                        work_times = outer_positions[2].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 2 else ""
                        location = outer_positions[3].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 3 else ""
            except Exception as e:
                # If extraction fails, try to get text from position_summary_details directly
                try:
                    summary_text = position_summary_details.text
                    if summary_text:
                        lines = summary_text.split("\n")
                        if len(lines) >= 1:
                            position_title = lines[0].strip() if lines[0].strip() else ""
                        if len(lines) >= 2:
                            company = lines[1].strip() if lines[1].strip() else ""
                except:
                    pass

            # Safely extract times and duration
            if work_times:
                parts = work_times.split("·")
                times = parts[0].strip() if parts else ""
                duration = parts[1].strip() if len(parts) > 1 else None
            else:
                times = ""
                duration = None

            # Parse date range from times string
            # Format is typically: "Jan 2014 - Present" or "Jan 2014 - Dec 2018"
            from_date = ""
            to_date = ""
            
            if times:
                # Check if it contains a date range separator
                if " - " in times or " – " in times or " -" in times:
                    # Split by dash (handle both regular and em dash)
                    date_parts = times.replace(" – ", " - ").replace("–", " - ").split(" - ")
                    if len(date_parts) >= 2:
                        from_date = date_parts[0].strip()
                        to_date = date_parts[1].strip()
                        # If to_date is "Present", keep it as is, otherwise parse it
                        if to_date.lower() in ["present", "current"]:
                            to_date = "Present"
                        elif not to_date or to_date == "":
                            to_date = "Present"
                    else:
                        # Only one date found, assume it's the start date
                        from_date = date_parts[0].strip()
                        to_date = "Present"
                else:
                    # No dash found, try to extract first date-like pattern
                    # Look for month and year pattern
                    words = times.split()
                    if len(words) >= 2:
                        # Try to find month and year
                        month_year_pattern = []
                        for i, word in enumerate(words):
                            if word.lower() in ["jan", "january", "feb", "february", "mar", "march", 
                                               "apr", "april", "may", "jun", "june", "jul", "july",
                                               "aug", "august", "sep", "september", "oct", "october",
                                               "nov", "november", "dec", "december"]:
                                if i + 1 < len(words) and words[i+1].isdigit():
                                    month_year_pattern = [word, words[i+1]]
                                    break
                        
                        if month_year_pattern:
                            from_date = " ".join(month_year_pattern)
                            to_date = "Present"
                        else:
                            # Fallback: take first 2 words as date
                            from_date = " ".join(words[:2])
                            to_date = "Present"
                    else:
                        from_date = times
                        to_date = "Present"
            
            if position_summary_text and any(element.get_attribute("class") == "pvs-list__container" for element in position_summary_text.find_elements(By.XPATH, "*")):
                try:
                    inner_positions = (position_summary_text.find_element(By.CLASS_NAME,"pvs-list__container")
                                    .find_element(By.XPATH,"*").find_element(By.XPATH,"*").find_element(By.XPATH,"*")
                                    .find_elements(By.CLASS_NAME,"pvs-list__paged-list-item"))
                except NoSuchElementException:
                    inner_positions = []
            else:
                inner_positions = []
            
            if len(inner_positions) > 1:
                descriptions = inner_positions
                for description in descriptions:
                    try:
                        res = description.find_element(By.TAG_NAME,"a").find_elements(By.XPATH,"*")
                        position_title_elem = res[0] if len(res) > 0 else None
                        work_times_elem = res[1] if len(res) > 1 else None
                        location_elem = res[2] if len(res) > 2 else None

                        location = location_elem.find_element(By.XPATH,"*").text if location_elem else None
                        position_title = position_title_elem.find_element(By.XPATH,"*").find_element(By.TAG_NAME,"*").text if position_title_elem else ""
                        work_times = work_times_elem.find_element(By.XPATH,"*").text if work_times_elem else ""
                        
                        # Safely extract times and duration
                        if work_times:
                            parts = work_times.split("·")
                            times = parts[0].strip() if parts else ""
                            duration = parts[1].strip() if len(parts) > 1 else None
                        else:
                            times = ""
                            duration = None
                        
                        # Parse date range from times string
                        # Format is typically: "Jan 2014 - Present" or "Jan 2014 - Dec 2018"
                        from_date = ""
                        to_date = ""
                        
                        if times:
                            # Check if it contains a date range separator
                            if " - " in times or " – " in times or " -" in times:
                                # Split by dash (handle both regular and em dash)
                                date_parts = times.replace(" – ", " - ").replace("–", " - ").split(" - ")
                                if len(date_parts) >= 2:
                                    from_date = date_parts[0].strip()
                                    to_date = date_parts[1].strip()
                                    # If to_date is "Present", keep it as is, otherwise parse it
                                    if to_date.lower() in ["present", "current"]:
                                        to_date = "Present"
                                    elif not to_date or to_date == "":
                                        to_date = "Present"
                                else:
                                    # Only one date found, assume it's the start date
                                    from_date = date_parts[0].strip()
                                    to_date = "Present"
                            else:
                                # No dash found, try to extract first date-like pattern
                                words = times.split()
                                if len(words) >= 2:
                                    # Try to find month and year
                                    month_year_pattern = []
                                    for i, word in enumerate(words):
                                        if word.lower() in ["jan", "january", "feb", "february", "mar", "march", 
                                                           "apr", "april", "may", "jun", "june", "jul", "july",
                                                           "aug", "august", "sep", "september", "oct", "october",
                                                           "nov", "november", "dec", "december"]:
                                            if i + 1 < len(words) and words[i+1].isdigit():
                                                month_year_pattern = [word, words[i+1]]
                                                break
                                    
                                    if month_year_pattern:
                                        from_date = " ".join(month_year_pattern)
                                        to_date = "Present"
                                    else:
                                        # Fallback: take first 2 words as date
                                        from_date = " ".join(words[:2])
                                        to_date = "Present"
                                else:
                                    from_date = times
                                    to_date = "Present"

                        experience = Experience(
                            position_title=position_title,
                            from_date=from_date,
                            to_date=to_date,
                            duration=duration,
                            location=location,
                            description=description,
                            institution_name=company,
                            linkedin_url=company_linkedin_url
                        )
                        self.add_experience(experience)
                    except (NoSuchElementException, IndexError) as e:
                        # Skip this description if elements are missing
                        continue
            else:
                # Single position (not nested)
                description = position_summary_text.text if position_summary_text else ""
                
                # Only create experience if we have at least a position title or company name
                if position_title or company:
                    experience = Experience(
                        position_title=position_title if position_title else None,
                        from_date=from_date if from_date else None,
                        to_date=to_date if to_date else None,
                        duration=duration,
                        location=location if location else None,
                        description=description if description else None,
                        institution_name=company if company else None,
                        linkedin_url=company_linkedin_url
                    )
                    self.add_experience(experience)

    def get_educations(self):
        url = os.path.join(self.linkedin_url, "details/education")
        self.driver.get(url)
        # Random delay after page load
        if self.use_anti_detection:
            random_delay(self.random_delay_min, self.random_delay_max)
        self.focus()
        main = self.wait_for_element_to_load(by=By.TAG_NAME, name="main")
        self.scroll_to_half()
        # Random delay after scrolling
        if self.use_anti_detection:
            random_delay(0.5, 1.5)
        self.scroll_to_bottom()
        try:
            main_list = self.wait_for_element_to_load(name="pvs-list__container", base=main)
        except:
            # No educations found - profile might have no education section
            print("No educations found on this profile")
            return
        
        positions_list = main_list.find_elements(By.CLASS_NAME,"pvs-list__paged-list-item")
        if not positions_list:
            # No positions found
            print("No educations found on this profile")
            return
            
        for position in positions_list:
            try:
                position = position.find_element(By.CSS_SELECTOR, "div[data-view-name='profile-component-entity']")
                
                # Fix: Handle case where more than 2 elements are returned
                elements = position.find_elements(By.XPATH,"*")
                if len(elements) < 2:
                    continue  # Skip if we don't have enough elements
                    
                institution_logo_elem = elements[0]
                position_details = elements[1]

                # institution elem
                try:
                    institution_linkedin_url = institution_logo_elem.find_element(By.XPATH,"*").get_attribute("href")
                except NoSuchElementException:
                    institution_linkedin_url = None

                # position details
                position_details_list = position_details.find_elements(By.XPATH,"*")
                position_summary_details = position_details_list[0] if len(position_details_list) > 0 else None
                position_summary_text = position_details_list[1] if len(position_details_list) > 1 else None
                
                if not position_summary_details:
                    continue
                    
                outer_positions = position_summary_details.find_element(By.XPATH,"*").find_elements(By.XPATH,"*")

                institution_name = outer_positions[0].find_element(By.TAG_NAME,"span").text if outer_positions else ""
                degree = outer_positions[1].find_element(By.TAG_NAME,"span").text if len(outer_positions) > 1 else None

                from_date = None
                to_date = None
                
                if len(outer_positions) > 2:
                    try:
                        times = outer_positions[2].find_element(By.TAG_NAME,"span").text

                        if times and "-" in times:
                            split_times = times.split(" ")
                            dash_index = split_times.index("-") if "-" in split_times else -1
                            
                            if dash_index > 0:
                                from_date = split_times[dash_index-1]
                            if dash_index < len(split_times) - 1:
                                to_date = split_times[-1]
                    except (NoSuchElementException, ValueError):
                        from_date = None
                        to_date = None

                description = position_summary_text.text if position_summary_text else ""

                education = Education(
                    from_date=from_date,
                    to_date=to_date,
                    description=description,
                    degree=degree,
                    institution_name=institution_name,
                    linkedin_url=institution_linkedin_url
                )
                self.add_education(education)
            except (NoSuchElementException, IndexError) as e:
                # Skip this education entry if elements are missing
                continue

    def get_name_and_location(self):
        """Extract name and location from LinkedIn profile with multiple fallback strategies."""
        try:
            # Strategy 1: Try newer LinkedIn structure
            try:
                # Wait for the main profile section
                main_section = WebDriverWait(self.driver, self.__WAIT_FOR_ELEMENT_TIMEOUT).until(
                    EC.presence_of_element_located((By.TAG_NAME, "main"))
                )
                
                # Try to find name more specifically - look for profile name in top card area
                # Strategy A: Look for specific profile top card section first
                try:
                    # Try to find the profile top card section
                    top_card_selectors = [
                        "div[data-test-id='top-card']",
                        "section[data-test-id='top-card']",
                        "div.pv-text-details__left-panel",
                        "div.mt2.relative",
                    ]
                    
                    for selector in top_card_selectors:
                        try:
                            top_card = main_section.find_element(By.CSS_SELECTOR, selector)
                            # Look for name within top card
                            name_in_card = top_card.find_elements(By.CSS_SELECTOR, "span.text-heading-xlarge, h1.text-heading-xlarge, h1")
                            if name_in_card:
                                for elem in name_in_card:
                                    text = elem.text.strip()
                                    if text and len(text.split()) >= 2 and len(text.split()) <= 5:
                                        if "feed" not in text.lower() and "update" not in text.lower():
                                            self.name = text
                                            break
                                if self.name:
                                    break
                        except:
                            continue
                except:
                    pass
                
                # Strategy B: If not found in top card, try all text-heading-xlarge elements with filtering
                if not self.name:
                    name_spans = main_section.find_elements(By.CSS_SELECTOR, "span.text-heading-xlarge, h1.text-heading-xlarge")
                    if name_spans:
                        # Filter out navigation/feed elements - profile name should be in top card
                        for span in name_spans:
                            text = span.text.strip()
                            # Profile names are usually 2-3 words, not single words like "feed updates"
                            # Also check that it's not too long (profile names are usually short)
                            if text and len(text.split()) >= 2 and len(text.split()) <= 5 and len(text) < 50:
                                # Check if it's not a navigation element
                                excluded_words = ["feed", "update", "navigation", "menu", "search", "notifications", "messages"]
                                if not any(word in text.lower() for word in excluded_words):
                                    # Check if it looks like a name (contains capital letters, not all caps)
                                    if text[0].isupper() and not text.isupper():
                                        self.name = text
                                        break
                        if not self.name and name_spans:
                            # Fallback: try to find the first one that looks like a name
                            for span in name_spans:
                                text = span.text.strip()
                                if text and 2 <= len(text.split()) <= 5 and len(text) < 50:
                                    if text[0].isupper():
                                        self.name = text
                                        break
                            # Last resort: use first element
                            if not self.name:
                                self.name = name_spans[0].text.strip()
                
                # Strategy C: If still not found, try h1 elements but filter them
                if not self.name:
                    name_elements = main_section.find_elements(By.TAG_NAME, "h1")
                    for h1 in name_elements:
                        text = h1.text.strip()
                        # Filter out navigation/feed elements
                        if text and len(text.split()) >= 2 and len(text.split()) <= 5:
                            if "feed" not in text.lower() and "update" not in text.lower():
                                self.name = text
                                break
                    if not self.name and name_elements:
                        self.name = name_elements[0].text.strip()
                
                # Try to find location
                location = None
                # Try multiple location selectors
                location_selectors = [
                    "span.text-body-small.inline.t-black--light",
                    "span.text-body-small",
                    "div.text-body-small",
                    "span[data-test-id='top-card-location']",
                ]
                
                for selector in location_selectors:
                    try:
                        location_elements = main_section.find_elements(By.CSS_SELECTOR, selector)
                        for elem in location_elements:
                            text = elem.text.strip()
                            if text and len(text) > 0 and len(text) < 100:  # Reasonable location length
                                location = text
                                break
                        if location:
                            break
                    except:
                        continue
                
                if location:
                    self.location = location
                else:
                    self.location = None
                    
            except Exception as e:
                # Strategy 2: Try older LinkedIn structure
                try:
                    top_panel = self.driver.find_element(By.XPATH, "//*[@class='mt2 relative']")
                    self.name = top_panel.find_element(By.TAG_NAME, "h1").text.strip()
                    self.location = top_panel.find_element(By.XPATH, "//*[@class='text-body-small inline t-black--light break-words']").text.strip()
                except:
                    # Strategy 3: Try finding by data attributes
                    try:
                        # Look for profile name in any h1
                        name_elem = self.driver.find_element(By.CSS_SELECTOR, "main h1, h1.text-heading-xlarge")
                        self.name = name_elem.text.strip()
                        
                        # Try to find location near the name
                        location_elem = self.driver.find_element(By.CSS_SELECTOR, "span.text-body-small.inline, div.text-body-small")
                        self.location = location_elem.text.strip() if location_elem else None
                    except:
                        # Last resort: try to get name from page title or URL
                        try:
                            # Try to extract name from page title
                            page_title = self.driver.title
                            if "| LinkedIn" in page_title:
                                self.name = page_title.split("| LinkedIn")[0].strip()
                            elif "LinkedIn" in page_title:
                                self.name = page_title.split("LinkedIn")[0].strip()
                            
                            # If still not found, try to extract from URL
                            if not self.name and self.linkedin_url:
                                # URL format: https://www.linkedin.com/in/name-here/
                                url_parts = self.linkedin_url.split("/in/")
                                if len(url_parts) > 1:
                                    name_from_url = url_parts[-1].rstrip("/").replace("-", " ").title()
                                    self.name = name_from_url
                        except:
                            pass
                        
                        if not self.name:
                            self.name = None
                            self.location = None
                            print(f"Warning: Could not extract name and location. LinkedIn structure may have changed.")
        except Exception as e:
            print(f"Error extracting name and location: {e}")
            # Try fallback: extract from page title or URL
            try:
                page_title = self.driver.title
                if "| LinkedIn" in page_title:
                    self.name = page_title.split("| LinkedIn")[0].strip()
                elif self.linkedin_url:
                    url_parts = self.linkedin_url.split("/in/")
                    if len(url_parts) > 1:
                        name_from_url = url_parts[-1].rstrip("/").replace("-", " ").title()
                        self.name = name_from_url
            except:
                self.name = None
            self.location = None

    def get_about(self):
        try:
            about = self.driver.find_element(By.ID,"about").find_element(By.XPATH,"..").find_element(By.CLASS_NAME,"display-flex").text
        except NoSuchElementException :
            about=None
        self.about = about
    
    def get_headline(self):
        """Extract the current headline/title from the profile."""
        try:
            main_section = self.driver.find_element(By.TAG_NAME, "main")
            
            # Try multiple selectors for headline
            headline_selectors = [
                "div.text-body-medium.break-words",
                "div.text-body-medium",
                "span.text-body-medium",
                "div[data-test-id='top-card-headline']",
                "div.pv-text-details__left-panel div.text-body-medium",
            ]
            
            for selector in headline_selectors:
                try:
                    headline_elem = main_section.find_element(By.CSS_SELECTOR, selector)
                    headline_text = headline_elem.text.strip()
                    if headline_text and len(headline_text) > 0:
                        self.headline = headline_text
                        return
                except:
                    continue
            
            # If not found, try to find text-body-medium class
            try:
                headline_elems = main_section.find_elements(By.CSS_SELECTOR, ".text-body-medium")
                for elem in headline_elems:
                    text = elem.text.strip()
                    # Headlines are usually longer than names but shorter than descriptions
                    if text and 5 < len(text) < 200:
                        self.headline = text
                        return
            except:
                pass
                
            self.headline = None
        except:
            self.headline = None

    def scrape_logged_in(self, close_on_complete=True):
        driver = self.driver
        duration = None
        
        # Ensure we're on the correct profile URL
        if self.linkedin_url:
            current_url = driver.current_url
            # Check if we're already on the profile page (or a subpage)
            if self.linkedin_url not in current_url:
                driver.get(self.linkedin_url)
                if self.use_anti_detection:
                    random_delay(self.random_delay_min, self.random_delay_max)

        root = WebDriverWait(driver, self.__WAIT_FOR_ELEMENT_TIMEOUT).until(
            EC.presence_of_element_located(
                (
                    By.TAG_NAME,
                    self.__TOP_CARD,
                )
            )
        )
        self.focus()
        # Random delay instead of fixed wait
        if self.use_anti_detection:
            random_delay(3.0, 7.0)
        else:
            self.wait(5)
        
        # Scroll to top to ensure page is loaded
        driver.execute_script("window.scrollTo(0, 0);")
        if self.use_anti_detection:
            random_delay(1.0, 2.0)
        
        # Wait for page to be fully loaded
        try:
            WebDriverWait(driver, self.__WAIT_FOR_ELEMENT_TIMEOUT).until(
                EC.presence_of_element_located((By.TAG_NAME, "h1"))
            )
        except:
            pass  # Continue even if h1 not found immediately

        # get name and location
        self.get_name_and_location()
        
        # get headline (current title/position)
        self.get_headline()

        self.open_to_work = self.is_open_to_work()

        # get about
        self.get_about()
        driver.execute_script(
            "window.scrollTo(0, Math.ceil(document.body.scrollHeight/2));"
        )
        # Random delay after scrolling
        if self.use_anti_detection:
            random_delay(0.5, 1.5)
        driver.execute_script(
            "window.scrollTo(0, Math.ceil(document.body.scrollHeight/1.5));"
        )
        # Random delay after scrolling
        if self.use_anti_detection:
            random_delay(0.5, 1.5)

        # get experience
        self.get_experiences()

        # get education
        self.get_educations()

        driver.get(self.linkedin_url)
        # Random delay after navigation
        if self.use_anti_detection:
            random_delay(self.random_delay_min, self.random_delay_max)

        # get interest
        try:

            _ = WebDriverWait(driver, self.__WAIT_FOR_ELEMENT_TIMEOUT).until(
                EC.presence_of_element_located(
                    (
                        By.XPATH,
                        "//*[@class='pv-profile-section pv-interests-section artdeco-container-card artdeco-card ember-view']",
                    )
                )
            )
            interestContainer = driver.find_element(By.XPATH,
                "//*[@class='pv-profile-section pv-interests-section artdeco-container-card artdeco-card ember-view']"
            )
            for interestElement in interestContainer.find_elements(By.XPATH,
                "//*[@class='pv-interest-entity pv-profile-section__card-item ember-view']"
            ):
                interest = Interest(
                    interestElement.find_element(By.TAG_NAME, "h3").text.strip()
                )
                self.add_interest(interest)
        except:
            pass

        # get accomplishment
        try:
            _ = WebDriverWait(driver, self.__WAIT_FOR_ELEMENT_TIMEOUT).until(
                EC.presence_of_element_located(
                    (
                        By.XPATH,
                        "//*[@class='pv-profile-section pv-accomplishments-section artdeco-container-card artdeco-card ember-view']",
                    )
                )
            )
            acc = driver.find_element(By.XPATH,
                "//*[@class='pv-profile-section pv-accomplishments-section artdeco-container-card artdeco-card ember-view']"
            )
            for block in acc.find_elements(By.XPATH,
                "//div[@class='pv-accomplishments-block__content break-words']"
            ):
                category = block.find_element(By.TAG_NAME, "h3")
                for title in block.find_element(By.TAG_NAME,
                    "ul"
                ).find_elements(By.TAG_NAME, "li"):
                    accomplishment = Accomplishment(category.text, title.text)
                    self.add_accomplishment(accomplishment)
        except:
            pass

        # get connections
        try:
            driver.get("https://www.linkedin.com/mynetwork/invite-connect/connections/")
            # Random delay after page load
            if self.use_anti_detection:
                random_delay(self.random_delay_min, self.random_delay_max)
            _ = WebDriverWait(driver, self.__WAIT_FOR_ELEMENT_TIMEOUT).until(
                EC.presence_of_element_located((By.CLASS_NAME, "mn-connections"))
            )
            connections = driver.find_element(By.CLASS_NAME, "mn-connections")
            if connections is not None:
                for conn in connections.find_elements(By.CLASS_NAME, "mn-connection-card"):
                    anchor = conn.find_element(By.CLASS_NAME, "mn-connection-card__link")
                    url = anchor.get_attribute("href")
                    name = conn.find_element(By.CLASS_NAME, "mn-connection-card__details").find_element(By.CLASS_NAME, "mn-connection-card__name").text.strip()
                    occupation = conn.find_element(By.CLASS_NAME, "mn-connection-card__details").find_element(By.CLASS_NAME, "mn-connection-card__occupation").text.strip()

                    contact = Contact(name=name, occupation=occupation, url=url)
                    self.add_contact(contact)
        except:
            connections = None

        if close_on_complete:
            driver.quit()

    @property
    def company(self):
        # Try to extract company from headline first, then fall back to first experience
        if self.headline:
            # Headline format is usually "Title at Company" or just "Title"
            if " at " in self.headline:
                parts = self.headline.split(" at ")
                if len(parts) >= 2:
                    return parts[-1].strip()
        
        # Fallback to first experience
        if self.experiences:
            return (
                self.experiences[0].institution_name
                if self.experiences[0].institution_name
                else None
            )
        return None

    @property
    def job_title(self):
        # Try to extract title from headline first, then fall back to first experience
        if self.headline:
            # Headline format is usually "Title at Company" or just "Title"
            if " at " in self.headline:
                parts = self.headline.split(" at ")
                return parts[0].strip()
            else:
                return self.headline.strip()
        
        # Fallback to first experience
        if self.experiences:
            return (
                self.experiences[0].position_title
                if self.experiences[0].position_title
                else None
            )
        return None

    def __repr__(self):
        return "<Person {name}\n\nAbout\n{about}\n\nExperience\n{exp}\n\nEducation\n{edu}\n\nInterest\n{int}\n\nAccomplishments\n{acc}\n\nContacts\n{conn}>".format(
            name=self.name,
            about=self.about,
            exp=self.experiences,
            edu=self.educations,
            int=self.interests,
            acc=self.accomplishments,
            conn=self.contacts,
        )
