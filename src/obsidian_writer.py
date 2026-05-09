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


def build_note_content(
    topic: str,
    date: str,
    tags: list[str],
    summary: str,
    key_concepts: list[str],
    sources: list[tuple[str, str]],
    notebook_url: str,
    downloads_dir: str,
    related_slugs: list[str],
) -> str:
    tag_str = ", ".join(tags)
    concepts_block = "\n".join(f"- {c}" for c in key_concepts)
    sources_block = "\n".join(f"- [{title}]({url})" for title, url in sources)

    outputs_block = "\n".join([
        f"🎙️ [Audio Overview]({downloads_dir}audio-overview.mp3)",
        f"🎬 [Video Overview]({downloads_dir}video-overview.mp4)",
        f"📊 [Slide Deck PDF]({downloads_dir}slides.pdf)",
        f"📊 [Slide Deck PPTX]({downloads_dir}slides.pptx)",
        f"📖 [Study Guide]({downloads_dir}study-guide.md)",
        f"📝 [Report]({downloads_dir}report.md)",
    ])

    related_block = ""
    if related_slugs:
        links = "\n".join(f"- [[{slug}]]" for slug in related_slugs)
        related_block = f"\n## Related Notes\n{links}\n"

    return f"""---
tags: [{tag_str}]
date: {date}
notebooklm: {notebook_url}
---

# {topic}

## Summary
{summary}

## Key Concepts
{concepts_block}

## Sources
{sources_block}

## NotebookLM Outputs
[Open in NotebookLM]({notebook_url})

{outputs_block}
{related_block}"""
