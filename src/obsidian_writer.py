import re
import os


def slugify(text: str) -> str:
    """Convert a topic string to a URL-safe filename slug."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"[\s-]+", "-", text)
    return text.strip("-")


def resolve_domain_folder(research_root: str, domain: str) -> str:
    """Return path to domain subfolder, creating it if needed."""
    folder = os.path.join(research_root, domain)
    os.makedirs(folder, exist_ok=True)
    return folder
