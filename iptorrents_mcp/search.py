"""Torrent search functionality."""

from bs4 import BeautifulSoup
from typing import List, Optional
from .models import Torrent, AuthConfig
from .http_client import IptorrentsClient

def search(auth: AuthConfig, query: str, limit: int = 10, sort: Optional[str] = None) -> List[Torrent]:
    """Search for torrents on iptorrents."""
    
    with IptorrentsClient(auth) as client:
        params = {
            "q": query,
            "qf": "",
        }
        
        if sort:
            sort_map = {
                "seeders": "seeders",
                "leechers": "leechers",
                "size": "size",
                "downloads": "completed",
                "name": "name",
                "age": "age",
            }
            if sort in sort_map:
                params["o"] = sort_map[sort]
        
        response = client.get("/t", params=params)
        response.raise_for_status()
        
        return parse_results(response.text, limit)

def parse_results(html: str, limit: int = 10) -> List[Torrent]:
    """Parse search results HTML."""
    
    soup = BeautifulSoup(html, "html.parser")
    
    # Check if logged in
    if "sign in" in html.lower():
        raise Exception("Not logged in to iptorrents")
    
    table = soup.find("table", {"id": "torrents"})
    if not table:
        raise Exception("Unexpected search page layout")
    
    torrents = []
    for row in table.find_all("tr")[1:]:  # Skip header
        if len(torrents) >= limit:
            break
        
        cols = row.find_all("td")
        if len(cols) < 9:
            continue
        
        try:
            # Extract data from columns
            category = cols[0].find("img").get("alt", "Unknown") if cols[0].find("img") else "Unknown"
            
            name_link = cols[1].find("a", href=lambda x: x and x.startswith("/t/"))
            if not name_link:
                continue
            
            name = name_link.text.strip()
            torrent_id = int(name_link["href"].split("/")[2])
            
            size = cols[-4].text.strip()
            downloads = int(cols[-3].text.strip())
            seeders = int(cols[-2].text.strip())
            leechers = int(cols[-1].text.strip())
            
            added = cols[1].find("div", class_="sub")
            added_text = added.text.strip() if added else ""
            
            # Check for freeleech
            freeleech = "freeleech" in cols[1].text.lower()
            
            # Build download URL
            dl_link = cols[1].find("a", href=lambda x: x and "download.php" in x)
            download_url = dl_link["href"] if dl_link else f"https://iptorrents.com/download.php/{torrent_id}/{torrent_id}.torrent"
            
            torrent = Torrent(
                id=torrent_id,
                name=name,
                category=category,
                size=size,
                seeders=seeders,
                leechers=leechers,
                downloads=downloads,
                added=added_text,
                freeleech=freeleech,
                download_url=download_url,
            )
            torrents.append(torrent)
        except (ValueError, AttributeError, KeyError) as e:
            continue
    
    return torrents
