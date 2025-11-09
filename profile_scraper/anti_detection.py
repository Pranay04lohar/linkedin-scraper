"""
Anti-detection utilities for LinkedIn scraping:
- User agent rotation
- Proxy rotation
- Custom headers
- Browser fingerprint randomization
- Randomized delays
"""
import random
import time
from typing import List, Optional, Dict
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities


# Realistic user agents (Windows, Mac, Linux)
USER_AGENTS = [
    # Chrome on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    # Chrome on Mac
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_6_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    # Chrome on Linux
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
]


def get_random_user_agent() -> str:
    """Get a random user agent from the list."""
    return random.choice(USER_AGENTS)


def get_custom_headers(user_agent: Optional[str] = None) -> Dict[str, str]:
    """Generate custom headers for requests."""
    if user_agent is None:
        user_agent = get_random_user_agent()
    
    return {
        "User-Agent": user_agent,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Cache-Control": "max-age=0",
    }


def setup_chrome_options(
    proxy: Optional[str] = None,
    user_agent: Optional[str] = None,
    headless: bool = False,
    disable_images: bool = False,
) -> Options:
    """
    Configure Chrome options with anti-detection features.
    
    Args:
        proxy: Proxy server in format 'host:port' or 'http://host:port' or 'socks5://host:port'
        user_agent: Custom user agent string
        headless: Run browser in headless mode
        disable_images: Disable image loading for faster scraping
    
    Returns:
        Configured ChromeOptions object
    """
    options = Options()
    
    # Get random user agent if not provided
    if user_agent is None:
        user_agent = get_random_user_agent()
    
    # Set user agent
    options.add_argument(f"user-agent={user_agent}")
    
    # Anti-detection flags
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    # Disable automation indicators
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    
    # Window size randomization (makes fingerprint less unique)
    window_sizes = [
        (1920, 1080),
        (1366, 768),
        (1536, 864),
        (1440, 900),
        (1280, 720),
    ]
    width, height = random.choice(window_sizes)
    options.add_argument(f"--window-size={width},{height}")
    
    # Proxy configuration
    if proxy:
        if not proxy.startswith(('http://', 'https://', 'socks5://')):
            proxy = f"http://{proxy}"
        options.add_argument(f"--proxy-server={proxy}")
    
    # Disable images for faster loading (optional)
    if disable_images:
        prefs = {
            "profile.managed_default_content_settings.images": 2,
            "profile.default_content_setting_values.notifications": 2,
        }
        options.add_experimental_option("prefs", prefs)
    
    # Headless mode
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
    
    # Language preferences
    options.add_argument("--lang=en-US,en")
    
    # Additional privacy settings
    options.add_argument("--disable-features=IsolateOrigins,site-per-process")
    options.add_argument("--disable-site-isolation-trials")
    
    return options


def random_delay(min_seconds: float = 1.0, max_seconds: float = 3.0):
    """
    Add a random delay between requests to mimic human behavior.
    
    Args:
        min_seconds: Minimum delay in seconds
        max_seconds: Maximum delay in seconds
    """
    delay = random.uniform(min_seconds, max_seconds)
    time.sleep(delay)


def random_long_delay(min_seconds: float = 5.0, max_seconds: float = 15.0):
    """
    Add a longer random delay (for page loads, etc.).
    
    Args:
        min_seconds: Minimum delay in seconds
        max_seconds: Maximum delay in seconds
    """
    delay = random.uniform(min_seconds, max_seconds)
    time.sleep(delay)


class ProxyRotator:
    """Manages proxy rotation for scraping."""
    
    def __init__(self, proxies: Optional[List[str]] = None):
        """
        Initialize proxy rotator.
        
        Args:
            proxies: List of proxy strings in format 'host:port' or 'http://host:port'
        """
        self.proxies = proxies or []
        self.current_index = 0
        self.failed_proxies = set()
    
    def add_proxy(self, proxy: str):
        """Add a proxy to the rotation pool."""
        if proxy not in self.proxies:
            self.proxies.append(proxy)
    
    def get_next_proxy(self) -> Optional[str]:
        """Get the next proxy in rotation."""
        if not self.proxies:
            return None
        
        # Filter out failed proxies
        available_proxies = [p for p in self.proxies if p not in self.failed_proxies]
        
        if not available_proxies:
            # Reset failed proxies if all are marked as failed
            self.failed_proxies.clear()
            available_proxies = self.proxies
        
        if available_proxies:
            proxy = random.choice(available_proxies)
            self.current_index = (self.current_index + 1) % len(available_proxies)
            return proxy
        
        return None
    
    def mark_proxy_failed(self, proxy: str):
        """Mark a proxy as failed."""
        self.failed_proxies.add(proxy)
    
    def reset_failed_proxies(self):
        """Reset the list of failed proxies."""
        self.failed_proxies.clear()


def format_proxy(proxy: str) -> str:
    """
    Format proxy string to ensure proper format.
    
    Args:
        proxy: Proxy in format 'host:port', 'http://host:port', or 'socks5://host:port'
    
    Returns:
        Formatted proxy string
    """
    if not proxy:
        return None
    
    # If already has protocol, return as is
    if proxy.startswith(('http://', 'https://', 'socks5://')):
        return proxy
    
    # Default to http://
    return f"http://{proxy}"

