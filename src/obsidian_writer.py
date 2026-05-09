import re
import os
import sys
import json
import argparse
from datetime import date as dt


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


def write_note(domain_folder: str, slug: str, content: str) -> str:
    """Write note content to domain_folder/slug.md. Returns the full path."""
    path = os.path.join(domain_folder, f"{slug}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path


def inject_backlink(note_path: str, slug: str) -> None:
    """Add [[slug]] to the Related Notes section of an existing note. No-op if already present."""
    with open(note_path, "r", encoding="utf-8") as f:
        content = f.read()

    link = f"[[{slug}]]"
    if link in content:
        return

    if "## Related Notes" in content:
        content = content.replace(
            "## Related Notes",
            f"## Related Notes\n- {link}",
            1,
        )
    else:
        content = content.rstrip() + f"\n\n## Related Notes\n- {link}\n"

    with open(note_path, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    parser = argparse.ArgumentParser(description="Write a research note to Obsidian")
    parser.add_argument("--vault", required=True, help="Path to Obsidian vault Research/ root")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--domain", required=True, help="Domain folder name, e.g. Finance")
    parser.add_argument("--summary", required=True)
    parser.add_argument("--tags", required=True, help="Comma-separated tags")
    parser.add_argument("--concepts", required=True, help="Comma-separated key concepts")
    parser.add_argument("--sources", required=True, help='JSON array of [title, url] pairs')
    parser.add_argument("--notebook-url", required=True)
    parser.add_argument("--downloads-dir", required=True)
    args = parser.parse_args()

    domain_folder = resolve_domain_folder(args.vault, args.domain)
    slug = slugify(args.topic)
    related = find_related_notes(domain_folder, exclude_slug=slug)

    content = build_note_content(
        topic=args.topic,
        date=dt.today().isoformat(),
        tags=[t.strip() for t in args.tags.split(",")],
        summary=args.summary,
        key_concepts=[c.strip() for c in args.concepts.split(",")],
        sources=json.loads(args.sources),
        notebook_url=args.notebook_url,
        downloads_dir=args.downloads_dir,
        related_slugs=related,
    )

    note_path = write_note(domain_folder, slug, content)

    for related_slug in related:
        related_path = os.path.join(domain_folder, f"{related_slug}.md")
        if os.path.exists(related_path):
            inject_backlink(related_path, slug)

    print(f"Note written: {note_path}")
    print(f"Backlinks injected into: {related}")


if __name__ == "__main__":
    main()
