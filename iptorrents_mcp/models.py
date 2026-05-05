"""Data models for iptorrents API."""

from dataclasses import dataclass

@dataclass
class Torrent:
    """Torrent search result."""
    id: int
    name: str
    category: str
    size: str
    seeders: int
    leechers: int
    downloads: int
    added: str
    freeleech: bool
    download_url: str

@dataclass
class AuthConfig:
    """Authentication configuration."""
    uid: str
    pass_cookie: str
    cf_clearance: str = ""
