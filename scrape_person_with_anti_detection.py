"""
Example of using Person scraper with anti-detection features:
- User agent rotation
- Proxy rotation
- Randomized delays
- Browser fingerprint randomization
"""
import os
import sys
from csv_exporter import export_person

# Add parent directory to path to import linkedin_scraper
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from profile_scraper import Person, actions
from profile_scraper.anti_detection import random_delay
from selenium import webdriver


def example_basic_anti_detection():
    """Basic example with anti-detection enabled (default)."""
    print("="*60)
    print("Example 1: Basic anti-detection (enabled by default)")
    print("="*60)
    
    # Get credentials from environment or prompt user
    email = os.getenv("LINKEDIN_USER")
    password = os.getenv("LINKEDIN_PASSWORD")
    
    if not email or not password:
        print("\nPlease enter your LinkedIn credentials:")
        email = input("LinkedIn Email: ")
        password = input("LinkedIn Password: ")
    
    # List of profile URLs to scrape
    profile_urls = [
        "https://www.linkedin.com/in/divyanshis-saasleadgen/",
        "https://www.linkedin.com/in/abhishek-6543/",
       
    ]
    
    print(f"\n📋 Total profiles to scrape: {len(profile_urls)}")
    print("="*60)
    
    # Initialize driver once for all profiles by creating first Person object
    print("\nInitializing scraper with anti-detection...")
    first_person = Person(
        profile_urls[0],  # Use first URL to initialize
        driver=None,  # Will create driver with anti-detection
        use_anti_detection=True,
        scrape=False,  # Don't scrape immediately
    )
    driver = first_person.driver
    
    # Login once
    print("\nLogging in to LinkedIn...")
    try:
        actions.login(driver, email, password)
        print("✓ Login successful!")
    except Exception as e:
        print(f"✗ Login failed: {e}")
        print("Please try logging in manually in the browser window.")
        input("Press Enter after logging in manually...")
    
    # Track success/failure
    successful = 0
    failed = 0
    
    # Process each profile
    for idx, profile_url in enumerate(profile_urls, 1):
        print("\n" + "="*60)
        print(f"Processing {idx}/{len(profile_urls)}: {profile_url}")
        print("="*60)
        
        try:
            # Create Person object for this profile (reuse driver)
            person = Person(
                profile_url,
                driver=driver,  # Reuse the same driver
                use_anti_detection=True,
                scrape=False,  # Don't scrape immediately
            )
            
            # Scrape the profile
            print(f"\nScraping profile data...")
            person.scrape(close_on_complete=False)
            print("✓ Scraping completed!")
            
            # Display summary
            print(f"\n📋 Profile Summary:")
            print(f"  Name: {person.name or 'N/A'}")
            print(f"  Company: {person.company or 'N/A'}")
            print(f"  Job Title: {person.job_title or 'N/A'}")
            print(f"  Experiences: {len(person.experiences)}")
            print(f"  Educations: {len(person.educations)}")
            
            # Export to CSV immediately after scraping
            try:
                export_person(
                    person,
                    profiles_csv="data/profiles.csv",
                    experiences_csv="data/experiences.csv",
                    educations_csv="data/educations.csv"
                )
                print(f"✓ Data exported to CSV files")
                successful += 1
            except Exception as e:
                print(f"✗ Failed to export CSV: {e}")
                failed += 1
            
            # Add random delay between profiles (except after the last one)
            if idx < len(profile_urls):
                print(f"\n⏳ Waiting before next profile...")
                random_delay(2.0, 5.0)  # 2-5 second delay between profiles
            
        except Exception as e:
            print(f"✗ Error scraping profile: {e}")
            failed += 1
            # Still add delay even on error
            if idx < len(profile_urls):
                print(f"\n⏳ Waiting before next profile...")
                random_delay(2.0, 5.0)
            continue
    
    # Final summary
    print("\n" + "="*60)
    print("SCRAPING SUMMARY")
    print("="*60)
    print(f"Total profiles: {len(profile_urls)}")
    print(f"✓ Successful: {successful}")
    print(f"✗ Failed: {failed}")
    print("="*60)
    
    # Keep browser open
    print("\nPress Enter to close browser...")
    input()
    driver.quit()
    print("✓ Done!")


def example_with_single_proxy():
    """Example with a single proxy."""
    print("\nExample 2: Using a single proxy")
    
    email = os.getenv("LINKEDIN_USER")
    password = os.getenv("LINKEDIN_PASSWORD")
    
    # Use a single proxy
    person = Person(
        "https://www.linkedin.com/in/andre-iguodala-65b48ab5",
        proxy="proxy.example.com:8080",  # Format: host:port
        # Or with protocol: "http://proxy.example.com:8080"
        # Or SOCKS5: "socks5://proxy.example.com:1080"
        use_anti_detection=True,
        scrape=False,
    )
    
    actions.login(person.driver, email, password)
    person.scrape(close_on_complete=False)
    
    print(f"Name: {person.name}")
    person.driver.quit()


def example_with_proxy_rotation():
    """Example with multiple proxies (rotation)."""
    print("\nExample 3: Using proxy rotation")
    
    email = os.getenv("LINKEDIN_USER")
    password = os.getenv("LINKEDIN_PASSWORD")
    
    # List of proxies for rotation
    proxies = [
        "proxy1.example.com:8080",
        "proxy2.example.com:8080",
        "http://proxy3.example.com:8080",
        "socks5://proxy4.example.com:1080",
    ]
    
    person = Person(
        "https://www.linkedin.com/in/andre-iguodala-65b48ab5",
        proxies=proxies,  # Will rotate through these proxies
        use_anti_detection=True,
        scrape=False,
    )
    
    actions.login(person.driver, email, password)
    person.scrape(close_on_complete=False)
    
    print(f"Name: {person.name}")
    person.driver.quit()


def example_with_custom_user_agent():
    """Example with custom user agent."""
    print("\nExample 4: Using custom user agent")
    
    email = os.getenv("LINKEDIN_USER")
    password = os.getenv("LINKEDIN_PASSWORD")
    
    custom_user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    
    person = Person(
        "https://www.linkedin.com/in/andre-iguodala-65b48ab5",
        user_agent=custom_user_agent,
        use_anti_detection=True,
        scrape=False,
    )
    
    actions.login(person.driver, email, password)
    person.scrape(close_on_complete=False)
    
    print(f"Name: {person.name}")
    person.driver.quit()


def example_with_custom_delays():
    """Example with custom delay ranges."""
    print("\nExample 5: Using custom delay ranges")
    
    email = os.getenv("LINKEDIN_USER")
    password = os.getenv("LINKEDIN_PASSWORD")
    
    person = Person(
        "https://www.linkedin.com/in/andre-iguodala-65b48ab5",
        random_delay_min=2.0,  # Minimum delay: 2 seconds
        random_delay_max=5.0,   # Maximum delay: 5 seconds
        use_anti_detection=True,
        scrape=False,
    )
    
    actions.login(person.driver, email, password)
    person.scrape(close_on_complete=False)
    
    print(f"Name: {person.name}")
    person.driver.quit()


def example_headless_mode():
    """Example with headless mode and image disabling."""
    print("\nExample 6: Headless mode with image disabling")
    
    email = os.getenv("LINKEDIN_USER")
    password = os.getenv("LINKEDIN_PASSWORD")
    
    person = Person(
        "https://www.linkedin.com/in/andre-iguodala-65b48ab5",
        headless=True,          # Run browser in headless mode
        disable_images=True,    # Don't load images (faster)
        use_anti_detection=True,
        scrape=False,
    )
    
    actions.login(person.driver, email, password)
    person.scrape(close_on_complete=False)
    
    print(f"Name: {person.name}")
    person.driver.quit()


def example_residential_proxies():
    """Example with residential proxies (Bright Data, Oxylabs, etc.)."""
    print("\nExample 7: Using residential proxies")
    
    email = os.getenv("LINKEDIN_USER")
    password = os.getenv("LINKEDIN_PASSWORD")
    
    # Residential proxy format depends on provider
    # Example for Bright Data:
    residential_proxies = [
        "brd-customer-xxx:password@brd.superproxy.io:22225",
        "brd-customer-xxx:password@brd.superproxy.io:22226",
    ]
    
    # Example for Oxylabs:
    # residential_proxies = [
    #     "customer-xxx:password@pr.oxylabs.io:7777",
    # ]
    
    person = Person(
        "https://www.linkedin.com/in/andre-iguodala-65b48ab5",
        proxies=residential_proxies,
        use_anti_detection=True,
        scrape=False,
    )
    
    actions.login(person.driver, email, password)
    person.scrape(close_on_complete=False)
    
    print(f"Name: {person.name}")
    person.driver.quit()


def example_disable_anti_detection():
    """Example with anti-detection disabled (original behavior)."""
    print("\nExample 8: Disabling anti-detection (original behavior)")
    
    email = os.getenv("LINKEDIN_USER")
    password = os.getenv("LINKEDIN_PASSWORD")
    
    person = Person(
        "https://www.linkedin.com/in/andre-iguodala-65b48ab5",
        use_anti_detection=False,  # Disable anti-detection
        scrape=False,
    )
    
    actions.login(person.driver, email, password)
    person.scrape(close_on_complete=False)
    
    print(f"Name: {person.name}")
    person.driver.quit()


if __name__ == "__main__":
    # Uncomment the example you want to run:
    
    # Basic example (recommended to start with)
    example_basic_anti_detection()
    
    # Other examples (uncomment to use):
    # example_with_single_proxy()
    # example_with_proxy_rotation()
    # example_with_custom_user_agent()
    # example_with_custom_delays()
    # example_headless_mode()
    # example_residential_proxies()
    # example_disable_anti_detection()

