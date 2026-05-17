import asyncio
import json
import logging
import re
import os
import random
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from playwright_stealth import Stealth
from fake_useragent import UserAgent

logger = logging.getLogger(__name__)

class StealthManager:
    def __init__(self):
        self.ua = UserAgent(os='windows', browsers=['chrome', 'edge'])

    def get_user_agent(self) -> str:
        return self.ua.random

    def get_viewport(self):
        viewports = [
            {"width": 1920, "height": 1080},
            {"width": 1366, "height": 768},
            {"width": 1536, "height": 864},
            {"width": 1440, "height": 900},
            {"width": 2560, "height": 1440},
        ]
        return random.choice(viewports)

    def get_locale(self):
        return random.choice(['en-US', 'en-GB', 'en-CA', 'en-AU'])

    def get_timezone(self):
        return random.choice(['America/New_York', 'America/Los_Angeles', 'Europe/London', 'Australia/Sydney'])

class ContentCleaner:
    NOISE_PATTERNS = [
        r'^\s*Subscribe\s*$', r'^\s*Share\s*$', r'^\s*Follow\s*$',
        r'^\s*Previous\s*$', r'^\s*Next\s*$', r'^\s*Tags?:\s*',
        r'^\s*Category:\s*', r'^\s*Posted\s+', r'^\s*By\s+',
        r'^\s*Author:\s*', r'^\s*Published\s+', r'^\s*Updated\s+',
        r'^\s*Share this\s*', r'^\s*Cookie\s*', r'^\s*Accept\s*$',
        r'^\s*Agree\s*$', r'^\s*Sign in\s*$', r'^\s*Log in\s*$'
    ]
    EXCLUDED_TAGS = {'script', 'style', 'noscript', 'meta', 'link', 'head', 'title', 'br', 'hr', 'svg', 'iframe'}
    
    @staticmethod
    def is_noise(text: str) -> bool:
        text = text.strip()
        if len(text) < 3: return True
        for pattern in ContentCleaner.NOISE_PATTERNS:
            if re.match(pattern, text, re.IGNORECASE): return True
        return False
    
    @staticmethod
    def clean_text(text: str) -> str:
        return re.sub(r'\s+', ' ', text).strip()
    
    @staticmethod
    def deduplicate_list(items: List[str]) -> List[str]:
        seen = set()
        result = []
        for item in items:
            if item not in seen:
                seen.add(item)
                result.append(item)
        return result

class HTMLParser:
    def __init__(self, html: str, inner_text: str, base_url: str):
        self.html = html
        self.inner_text = inner_text
        self.base_url = base_url
        self.parsed_url = urlparse(base_url)
        self.soup = BeautifulSoup(html, 'lxml')
        self._remove_noise_elements()
        self.full_text = self._extract_full_text()

    def _remove_noise_elements(self):
        for tag in ContentCleaner.EXCLUDED_TAGS:
            for element in self.soup.find_all(tag):
                element.decompose()
        for element in self.soup.find_all(['nav', 'footer', 'menu', 'sidebar', 'noscript', 'header']):
            element.decompose()

    def _extract_full_text(self) -> str:
        main_content = self.soup.find('main') or self.soup.find('article') or self.soup
        text_parts = []
        for element in main_content.find_all(['p', 'li', 'h1', 'h2', 'h3', 'h4', 'div', 'span', 'button']):
            classes = " ".join(element.get('class', [])).lower()
            if any(noise in classes for noise in ['cookie', 'banner', 'hidden', 'menu', 'sidebar', 'nav']):
                continue
            text = ContentCleaner.clean_text(element.get_text(separator=' '))
            if text and not ContentCleaner.is_noise(text) and len(text) > 10:
                text_parts.append(text)
        full_text = ' '.join(ContentCleaner.deduplicate_list(text_parts))
        if not full_text and self.inner_text:
             full_text = self.inner_text
        return ContentCleaner.clean_text(full_text)
        
    def extract_metrics(self) -> Dict[str, Any]:
        data = {}
        soup = BeautifulSoup(self.html, 'lxml')
        
        data['title'] = soup.title.get_text(strip=True) if soup.title else None
        meta_title = soup.find('meta', attrs={'name': 'title'})
        data['meta_title'] = meta_title['content'] if meta_title and 'content' in meta_title.attrs else data['title']
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        data['meta_description'] = meta_desc['content'] if meta_desc and 'content' in meta_desc.attrs else None
        canonical = soup.find('link', rel='canonical')
        data['canonical'] = canonical['href'] if canonical and 'href' in canonical.attrs else None
        
        data['og_tags'] = {meta.get('property'): meta.get('content') for meta in soup.find_all('meta', property=re.compile(r'^og:')) if meta.get('property')}
        
        data['headings'] = {
            'h1': [ContentCleaner.clean_text(h.get_text()) for h in soup.find_all('h1')][:5],
            'h2': [ContentCleaner.clean_text(h.get_text()) for h in soup.find_all('h2')][:10],
            'h3': [ContentCleaner.clean_text(h.get_text()) for h in soup.find_all('h3')][:10]
        }
        
        data['cleaned_text'] = self.full_text[:5000]
        data['word_count'] = len(self.full_text.split())
        
        data['has_schema'] = len(soup.find_all('script', type='application/ld+json')) > 0
        data['has_viewport'] = soup.find('meta', attrs={'name': 'viewport'}) is not None
        data['scripts_count'] = len(soup.find_all('script'))
        data['css_count'] = len(soup.find_all('link', rel='stylesheet'))
        data['images_count'] = len(soup.find_all('img'))
        data['images_missing_alt'] = sum(1 for img in soup.find_all('img') if not img.get('alt'))
        data['semantic_tags_count'] = {tag: len(soup.find_all(tag)) for tag in ['header', 'nav', 'main', 'article', 'section', 'aside', 'footer']}
        data['is_https'] = self.parsed_url.scheme == 'https'
        
        internal_links = set()
        for a in soup.find_all('a', href=True):
            href = a['href']
            if href.startswith(('#', 'javascript:', 'mailto:')): continue
            full_url = urljoin(self.base_url, href)
            if self.parsed_url.netloc in full_url:
                internal_links.add(full_url)
        data['internal_links_count'] = len(internal_links)
        
        return data

class RequestManager:
    def __init__(self, timeout: int = 35):
        self.timeout = timeout
        self.stealth = StealthManager()
        self.browser_data_dir = os.path.join(os.getcwd(), 'browser_data')
        os.makedirs(self.browser_data_dir, exist_ok=True)

    def _detect_block(self, text_content: str, status: int = 200) -> Tuple[bool, str]:
        if status in [403, 503, 429]: return True, f"HTTP {status}"
        text_lower = text_content.lower()
        if "just a moment..." in text_lower or "cf-challenge" in text_lower or "cloudflare" in text_lower:
            return True, "Cloudflare"
        if "enable javascript and cookies to continue" in text_lower or "please verify you are a human" in text_lower or "access denied" in text_lower:
            return True, "Generic Bot Protection"
        if "captcha" in text_lower:
            return True, "CAPTCHA"
        if "px-captcha" in text_lower or "perimeterx" in text_lower:
            return True, "PerimeterX"
        return False, "None"

    def _check_hydration(self, inner_text: str, html: str) -> bool:
        if len(inner_text) < 200: return False
        soup = BeautifulSoup(html, 'lxml')
        if len(soup.find_all('*')) < 50: return False
        if "react-root" in html or "__NEXT_DATA__" in html:
            if len(inner_text) < 300: return False
        return True

    async def fetch_chromium(self, url: str, attempt: int = 1) -> Dict[str, Any]:
        from backend.services.browser_pool import browser_pool
        
        context = await browser_pool.get_context()
        page = None
        try:
            page = await context.new_page()
            stealth = Stealth()
            await stealth.apply_stealth_async(page)
            
            # Random delay before request to mimic human
            await asyncio.sleep(random.uniform(0.5, 2.0))
                
            response = await page.goto(url, timeout=self.timeout * 1000, wait_until="domcontentloaded")
            status = response.status if response else 200
            
            # Human interaction
            try:
                await page.mouse.move(random.randint(100, 500), random.randint(100, 500))
                await page.wait_for_timeout(random.randint(200, 800))
                await page.mouse.wheel(0, random.randint(300, 700))
                await page.wait_for_timeout(random.randint(500, 1500))
            except: pass
            
            # Wait for network idle to allow hydration
            try:
                await page.wait_for_load_state("networkidle", timeout=8000)
            except: pass
            
            html = await page.content()
            try:
                inner_text = await page.evaluate("document.body.innerText")
            except:
                inner_text = BeautifulSoup(html, 'lxml').get_text(separator=' ')
            
            hydration_completed = self._check_hydration(inner_text, html)
            
            if not hydration_completed and attempt == 1:
                logger.info(f"Hydration incomplete for {url}, retrying extraction with extra wait...")
                try:
                    await page.evaluate("""
                        async () => {
                            for(let i=1; i<=5; i++) {
                                window.scrollTo(0, document.body.scrollHeight * (i/5));
                                await new Promise(r => setTimeout(r, 1000));
                            }
                            window.scrollTo(0, 0);
                        }
                    """)
                    await page.wait_for_timeout(4000)
                    html = await page.content()
                    try:
                        inner_text = await page.evaluate("document.body.innerText")
                    except:
                        pass
                    hydration_completed = self._check_hydration(inner_text, html)
                except: pass

            blocked, block_reason = self._detect_block(inner_text, status)
            
            screenshot_path = None
            if blocked or not hydration_completed or len(inner_text.split()) < 200:
                try:
                    domain = urlparse(url).netloc.replace(':', '_')
                    timestamp = int(time.time())
                    screenshot_path = f"storage/screenshots/{domain}_{timestamp}.png"
                    await page.screenshot(path=screenshot_path, full_page=False)
                except Exception as e:
                    logger.warning(f"Failed to capture screenshot: {e}")
                    screenshot_path = None
            
            await page.close()
            return {
                "success": True,
                "html": html,
                "inner_text": inner_text,
                "blocked": blocked,
                "block_reason": block_reason,
                "hydration_completed": hydration_completed,
                "status": status,
                "retries": attempt,
                "screenshot_path": f"/{screenshot_path}" if screenshot_path else None
            }
        except Exception as e:
            logger.error(f"Chromium fetch failed: {e}")
            if page:
                await page.close()
            if attempt < 2:
                logger.info(f"Retrying fetch for {url}")
                await asyncio.sleep(random.uniform(2.0, 5.0))
                return await self.fetch_chromium(url, attempt=attempt+1)
            return {"success": False, "error": str(e), "retries": attempt}

class WebScraper:
    def __init__(self, url: str):
        self.url = str(url)
        if not self.url.startswith(('http://', 'https://')):
            self.url = 'https://' + self.url
        self.request_manager = RequestManager()

    def _calculate_confidence(self, data: dict) -> int:
        score = 100
        words = data.get('word_count', 0)
        dom_size = data.get('dom_size', 0)
        
        if data.get('blocked_detected'):
            return 10
            
        if words == 0:
            return 15
        elif words < 100: score -= 30
        elif words < 300: score -= 15
        
        # DOM Sanity Checks
        text = data.get('cleaned_text', '')
        word_list = text.split()
        if words > 50:
            unique_ratio = len(set(word_list)) / words
            if unique_ratio < 0.2: # High repetition, likely garbage/spinner
                score -= 40
                data['block_reason'] = "Content Sanity Check Failed (Low Entropy)"
        
        if data.get('scripts_count', 0) > 20 and words < 50:
            score -= 30 # Script shell only
            
        if dom_size < 10000: score -= 20
        
        if not data.get('title'): score -= 15
        
        if not data.get('hydration_completed'): score -= 20
        
        headings = data.get('headings', {})
        if not headings.get('h1') and not headings.get('h2'):
            score -= 10
            
        return max(0, score)

    async def scrape(self) -> Dict[str, Any]:
        start_time = time.time()
        try:
            return await asyncio.wait_for(self._orchestrate(start_time), timeout=120.0)
        except asyncio.TimeoutError:
            logger.error(f"Global scrape timeout for {self.url}")
            return {"error": "Scraping timed out.", "extraction_method": "failed"}
        except Exception as e:
            logger.error(f"Critical error in scrape for {self.url}: {e}", exc_info=True)
            return {"error": f"An unexpected scraping error occurred: {str(e)}", "extraction_method": "failed"}

    async def _orchestrate(self, start_time) -> Dict[str, Any]:
        result = await self.request_manager.fetch_chromium(self.url)
        duration = round(time.time() - start_time, 2)
        
        if not result.get("success"):
            return {"error": "Failed to scrape.", "extraction_method": "failed"}
            
        html = result.get('html', '')
        inner_text = result.get('inner_text', '')
        blocked = result.get('blocked', False)
        
        parser = HTMLParser(html, inner_text, self.url)
        data = parser.extract_metrics()
        
        data['blocked_detected'] = blocked
        data['block_reason'] = result.get('block_reason', 'None')
        data['hydration_completed'] = result.get('hydration_completed', False)
        data['dom_size'] = len(html)
        data['rendered_content_size'] = len(html)
        data['extraction_duration'] = duration
        data['browser_engine'] = 'chromium_stealth'
        data['extraction_method'] = 'chromium_stealth'
        data['retries'] = result.get('retries', 1)
        data['js_execution_status'] = 'success' if result.get('hydration_completed') else 'partial'
        
        # Classification
        site_type = "landing_page"
        if "react-root" in html or "__NEXT_DATA__" in html:
            site_type = "spa_application"
            if len(inner_text) > 500: site_type = "ssr_application"
            
        if blocked:
            if "Cloudflare" in result.get('block_reason', ''):
                site_type = "cloudflare_protected"
            else:
                site_type = "protected_saas_application"
                
        # Additional generic classifications
        if site_type not in ["cloudflare_protected", "protected_saas_application"]:
             text_lower = data.get('cleaned_text', '').lower()
             title_lower = data.get('title', '').lower()
             if "pricing" in text_lower and "features" in text_lower and "sign up" in text_lower:
                 site_type = "saas"
             elif "add to cart" in text_lower or "checkout" in text_lower:
                 site_type = "ecommerce"
             elif "sign in" in text_lower and "password" in html.lower():
                 site_type = "auth_wall"
             elif data.get('word_count', 0) < 150 and ("chatgpt" in title_lower or "claude" in title_lower or "sign in" in title_lower or "log in" in title_lower):
                 site_type = "protected_saas_application"
                 data['blocked_detected'] = True # Force block detected for protected apps
                 data['block_reason'] = "Protected SaaS App Wall"
                 
        data['site_type'] = site_type
        
        confidence = self._calculate_confidence(data)
        data['confidence_score'] = confidence
        
        if confidence < 40:
            data['scrape_confidence'] = 'low'
            data['partial_analysis'] = True
        elif confidence < 70:
            data['scrape_confidence'] = 'medium'
            data['partial_analysis'] = False
        else:
            data['scrape_confidence'] = 'high'
            data['partial_analysis'] = False
            
        data['screenshot_path'] = result.get('screenshot_path')
        
        # Save snapshot on failure or low confidence
        if confidence < 50 or blocked:
            try:
                domain = urlparse(self.url).netloc.replace(':', '_')
                timestamp = int(time.time())
                snapshot_dir = f"storage/snapshots/{domain}_{timestamp}"
                os.makedirs(snapshot_dir, exist_ok=True)
                with open(os.path.join(snapshot_dir, 'raw.html'), 'w', encoding='utf-8') as f:
                    f.write(html)
                with open(os.path.join(snapshot_dir, 'extracted.txt'), 'w', encoding='utf-8') as f:
                    f.write(data.get('cleaned_text', ''))
                with open(os.path.join(snapshot_dir, 'metadata.json'), 'w', encoding='utf-8') as f:
                    meta_copy = data.copy()
                    meta_copy.pop('cleaned_text', None)
                    json.dump(meta_copy, f, indent=2)
                data['snapshot_dir'] = f"/{snapshot_dir}"
            except Exception as e:
                logger.warning(f"Failed to save snapshot for {self.url}: {e}")

        return data
