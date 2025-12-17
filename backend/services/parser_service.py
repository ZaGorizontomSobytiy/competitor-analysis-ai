"""Selenium web parser service with auto-parsing capabilities."""

import os
import time
from typing import List, Optional
from pathlib import Path
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager

from bs4 import BeautifulSoup

from backend.models.parser_result import ParserResult


class SeleniumParser:
    """Selenium-based web parser with full page screenshots and metadata extraction."""
    
    def __init__(self, headless: bool = True, timeout: int = 30, screenshot_dir: str = 'data/screenshots'):
        """Initialize Selenium parser.
        
        Args:
            headless: Run browser in headless mode
            timeout: Page load timeout in seconds
            screenshot_dir: Directory to save screenshots
        """
        self.headless = headless
        self.timeout = timeout
        self.screenshot_dir = Path(screenshot_dir)
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        
        self.driver: Optional[webdriver.Chrome] = None
    
    def _init_driver(self):
        """Initialize Chrome WebDriver."""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless=new')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.set_page_load_timeout(self.timeout)
    
    def _close_driver(self):
        """Close WebDriver."""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            finally:
                self.driver = None
    
    def parse_url(self, url: str) -> ParserResult:
        """Parse single URL with full data extraction.
        
        Args:
            url: URL to parse
            
        Returns:
            ParserResult with extracted data
        """
        try:
            self._init_driver()
            
            # Load page
            self.driver.get(url)
            
            # Wait for page to load
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.TAG_NAME, 'body'))
                )
            except TimeoutException:
                pass  # Continue anyway
            
            # Give JavaScript time to execute
            time.sleep(2)
            
            # Get page source
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'lxml')
            
            # Extract metadata
            metadata = self._extract_metadata(soup)
            
            # Extract content
            content = self._extract_content(soup)
            
            # Extract headings
            headings = self._extract_headings(soup)
            
            # Detect tech stack
            tech_stack = self._detect_tech_stack()
            
            # Take screenshot
            screenshot_path = self._take_screenshot(url)
            
            return ParserResult.create_success(
                url=url,
                title=metadata.get('title'),
                description=metadata.get('description'),
                keywords=metadata.get('keywords', []),
                og_title=metadata.get('og_title'),
                og_description=metadata.get('og_description'),
                og_image=metadata.get('og_image'),
                main_content=content,
                headings=headings,
                tech_stack=tech_stack,
                screenshot_path=screenshot_path
            )
            
        except Exception as e:
            return ParserResult.create_error(url=url, error=str(e))
        
        finally:
            self._close_driver()
    
    def _extract_metadata(self, soup: BeautifulSoup) -> dict:
        """Extract page metadata.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Dictionary with metadata
        """
        metadata = {}
        
        # Title
        title_tag = soup.find('title')
        metadata['title'] = title_tag.text.strip() if title_tag else None
        
        # Meta description
        desc_tag = soup.find('meta', attrs={'name': 'description'})
        if desc_tag:
            metadata['description'] = desc_tag.get('content', '').strip()
        
        # Keywords
        keywords_tag = soup.find('meta', attrs={'name': 'keywords'})
        if keywords_tag:
            keywords_str = keywords_tag.get('content', '')
            metadata['keywords'] = [k.strip() for k in keywords_str.split(',') if k.strip()]
        else:
            metadata['keywords'] = []
        
        # Open Graph
        og_title = soup.find('meta', attrs={'property': 'og:title'})
        if og_title:
            metadata['og_title'] = og_title.get('content', '').strip()
        
        og_desc = soup.find('meta', attrs={'property': 'og:description'})
        if og_desc:
            metadata['og_description'] = og_desc.get('content', '').strip()
        
        og_image = soup.find('meta', attrs={'property': 'og:image'})
        if og_image:
            metadata['og_image'] = og_image.get('content', '').strip()
        
        return metadata
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract main content from page.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Main content text
        """
        # Remove script and style elements
        for element in soup(['script', 'style', 'nav', 'footer', 'header']):
            element.decompose()
        
        # Try to find main content
        main_content = soup.find('main') or soup.find('article') or soup.find('body')
        
        if main_content:
            text = main_content.get_text(separator=' ', strip=True)
            # Limit content length
            return text[:5000] if len(text) > 5000 else text
        
        return ''
    
    def _extract_headings(self, soup: BeautifulSoup) -> List[str]:
        """Extract all headings from page.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of heading texts
        """
        headings = []
        
        for tag in ['h1', 'h2', 'h3']:
            for heading in soup.find_all(tag):
                text = heading.get_text(strip=True)
                if text and len(text) < 200:  # Reasonable heading length
                    headings.append(text)
        
        return headings[:20]  # Limit to 20 headings
    
    def _detect_tech_stack(self) -> List[str]:
        """Detect technologies used on the page.
        
        Returns:
            List of detected technologies
        """
        tech = []
        
        try:
            # Check for common JavaScript frameworks
            if self.driver.execute_script("return typeof React !== 'undefined'"):
                tech.append('React')
            
            if self.driver.execute_script("return typeof Vue !== 'undefined'"):
                tech.append('Vue.js')
            
            if self.driver.execute_script("return typeof angular !== 'undefined'"):
                tech.append('Angular')
            
            # Check for analytics
            if self.driver.execute_script("return typeof gtag !== 'undefined' || typeof ga !== 'undefined'"):
                tech.append('Google Analytics')
            
            if self.driver.execute_script("return typeof ym !== 'undefined'"):
                tech.append('Yandex.Metrica')
            
            # Check for jQuery
            if self.driver.execute_script("return typeof jQuery !== 'undefined'"):
                tech.append('jQuery')
            
        except WebDriverException:
            pass  # Ignore JavaScript execution errors
        
        return tech
    
    def _take_screenshot(self, url: str) -> str:
        """Take full page screenshot.
        
        Args:
            url: URL being captured
            
        Returns:
            Path to saved screenshot
        """
        try:
            # Generate filename from URL and timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            domain = url.split('//')[1].split('/')[0].replace('.', '_')
            filename = f'{domain}_{timestamp}.png'
            screenshot_path = self.screenshot_dir / filename
            
            # Take full page screenshot
            self.driver.save_screenshot(str(screenshot_path))
            
            return str(screenshot_path)
            
        except Exception as e:
            print(f"Screenshot error: {e}")
            return None


class AutoParser:
    """Automatic parser for configured competitor URLs."""
    
    def __init__(self, competitor_urls: List[str], parser: SeleniumParser = None):
        """Initialize auto parser.
        
        Args:
            competitor_urls: List of competitor URLs to parse
            parser: SeleniumParser instance (creates new if None)
        """
        self.competitor_urls = competitor_urls
        self.parser = parser or SeleniumParser()
    
    def parse_all_competitors(self) -> List[ParserResult]:
        """Parse all configured competitor URLs.
        
        Returns:
            List of ParserResult objects
        """
        results = []
        
        for url in self.competitor_urls:
            print(f"Parsing {url}...")
            result = self.parser.parse_url(url)
            results.append(result)
            
            # Small delay between requests
            time.sleep(2)
        
        return results

