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


def find_related_notes(domain_folder: str, exclude_slug: str = "") -> list[str]:
    """Return slugs of all .md notes in the domain folder, optionally excluding one."""
    if not os.path.isdir(domain_folder):
        return []
    return sorted(
        f[:-3]  # strip .md
        for f in os.listdir(domain_folder)
        if f.endswith(".md") and f[:-3] != exclude_slug
    )
