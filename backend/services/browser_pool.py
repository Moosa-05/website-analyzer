import asyncio
import logging
import os
import time
from playwright.async_api import async_playwright, BrowserContext
from backend.core.config import settings

logger = logging.getLogger(__name__)

class BrowserPoolManager:
    def __init__(self):
        self._pool_size = settings.MAX_CONCURRENT_BROWSERS
        self._contexts = []
        self._playwright = None
        self._lock = asyncio.Lock()
        self._context_lifetimes = {}
        self.MAX_CONTEXT_LIFETIME = 3600 # 1 hour
        self.MAX_PAGES_PER_CONTEXT = 50
        self.browser_data_dir = os.path.join(os.getcwd(), 'browser_data')
        os.makedirs(self.browser_data_dir, exist_ok=True)

    async def start(self):
        async with self._lock:
            if not self._playwright:
                logger.info("Initializing Playwright Browser Pool...")
                self._playwright = await async_playwright().start()

    async def get_context(self) -> BrowserContext:
        await self.start()
        
        async with self._lock:
            # Check for stale or exhausted contexts to recycle
            current_time = time.time()
            to_remove = []
            for ctx in self._contexts:
                stats = self._context_lifetimes[ctx]
                if current_time - stats['created_at'] > self.MAX_CONTEXT_LIFETIME or stats['pages_served'] > self.MAX_PAGES_PER_CONTEXT:
                    to_remove.append(ctx)
            
            for ctx in to_remove:
                logger.info("Recycling stale or exhausted browser context.")
                self._contexts.remove(ctx)
                try:
                    await ctx.close()
                except:
                    pass
                del self._context_lifetimes[ctx]

            # Try to return an existing context that isn't fully loaded
            if len(self._contexts) > 0:
                ctx = min(self._contexts, key=lambda c: len(c.pages))
                if len(ctx.pages) < settings.PAGE_POOL_SIZE:
                    self._context_lifetimes[ctx]['pages_served'] += 1
                    return ctx

            # Create new context if under limit
            if len(self._contexts) < self._pool_size:
                logger.info("Launching new browser context.")
                context = await self._playwright.chromium.launch_persistent_context(
                    user_data_dir=os.path.join(self.browser_data_dir, f"context_{len(self._contexts)}_{int(time.time())}"),
                    headless=settings.PLAYWRIGHT_HEADLESS,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--disable-infobars',
                        '--no-sandbox',
                        '--disable-setuid-sandbox',
                        '--disable-dev-shm-usage', # Prevent RAM explosions
                        '--window-position=0,0'
                    ]
                )
                
                await context.add_init_script('''
                    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                    Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3]});
                    Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']});
                ''')
                
                self._contexts.append(context)
                self._context_lifetimes[context] = {
                    'created_at': time.time(),
                    'pages_served': 1
                }
                return context

            # Wait for a context if pool is full
            # In a highly concurrent scenario, we wait shortly and retry.
            logger.warning("Browser pool exhausted. Returning least busy context.")
            ctx = min(self._contexts, key=lambda c: len(c.pages))
            self._context_lifetimes[ctx]['pages_served'] += 1
            return ctx

    async def close(self):
        async with self._lock:
            for ctx in self._contexts:
                try:
                    await ctx.close()
                except:
                    pass
            self._contexts.clear()
            if self._playwright:
                await self._playwright.stop()
                self._playwright = None

browser_pool = BrowserPoolManager()
