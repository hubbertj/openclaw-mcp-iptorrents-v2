"""HTTP client for iptorrents API."""

import httpx
from typing import Optional
from .models import AuthConfig, Torrent

BASE_URL = "https://iptorrents.com"
FIREFOX_UA = "Mozilla/5.0 (X11; Linux x86_64; rv:124.0) Gecko/20100101 Firefox/124.0"

class IptorrentsClient:
    """HTTP client for iptorrents with cookie-based auth."""
    
    def __init__(self, auth: AuthConfig, base_url: str = BASE_URL):
        self.base_url = base_url
        self.auth = auth
        
        # Build cookie header
        cookie = f"uid={auth.uid}; pass={auth.pass_cookie}"
        if auth.cf_clearance:
            cookie += f"; cf_clearance={auth.cf_clearance}"
        
        self.headers = {
            "User-Agent": FIREFOX_UA,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Cookie": cookie,
        }
        
        self.client = httpx.Client(headers=self.headers, follow_redirects=True)
    
    def get(self, path: str, **kwargs):
        """Make GET request."""
        url = f"{self.base_url}{path}"
        return self.client.get(url, **kwargs)
    
    def close(self):
        """Close the client."""
        self.client.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()
