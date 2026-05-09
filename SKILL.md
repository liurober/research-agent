---
name: research
description: Deep research agent — takes a topic, runs multi-source web research, populates a new NotebookLM notebook, generates all 5 output types (audio, video, slides, study guide, report), downloads artifacts, and writes a structured Obsidian note. Trigger: /research <topic>
---

# Research Agent

Full automated research pipeline. Invoke with `/research <topic>`.

---

## On Activation

1. Extract the topic from everything after `/research`.
2. Confirm with the user: "Starting research on: **{topic}**. Proceed? (y/n)"
3. Wait for confirmation before continuing.

---

## Phase 1 — Deep Research

### 1.1 Run targeted searches
Run 5–8 distinct web searches using the WebSearch tool. Vary the angle of each query to cover breadth:
- Core definition and overview
- How it works / mechanisms
- Real-world examples and case studies
- Expert opinions and critiques
- Recent news and developments
- YouTube explainers (search: "topic site:youtube.com")
- Academic or research angle

### 1.2 Fetch article content
For each promising result, use WebFetch to read the full article. Skip results that are paywalled, broken, or thin (< 500 words of substance).

### 1.3 Collect YouTube links
From your searches, identify 3–5 high-quality YouTube videos. Keep the full YouTube URL — NotebookLM imports YouTube directly.

### 1.4 Accept user-provided files
If the user has pasted PDF content or attached documents in the conversation, include those as sources too.

### 1.5 Curate top sources
Select the top 15–20 sources by relevance and quality. Prefer:
- Primary sources over commentary
- Recent over outdated (unless the topic is historical)
- Depth over length

Record the final source list as: `[(title, url), ...]`

---

## Phase 2 — NotebookLM

> Before running any command, verify auth: `notebooklm status`
> If auth fails, stop and tell the user to run `notebooklm login`.

### 2.1 Create notebook

```bash
notebooklm create "{topic}" --json
```

Parse the `notebook_id` from the JSON response. Use `-n {notebook_id}` on all subsequent commands.

### 2.2 Add all sources

Add each source one at a time. For URLs and YouTube links:
```bash
notebooklm source add "{url}" -n {notebook_id} --json
```

For any user-provided text content, save it to a temp file first:
```bash
echo "{content}" > /tmp/research-source.txt
notebooklm source add /tmp/research-source.txt -n {notebook_id} --json
```

Parse each `source_id` from the JSON responses.

### 2.3 Wait for all sources to be ready

For each source_id:
```bash
notebooklm source wait {source_id} -n {notebook_id} --timeout 120
```

### 2.4 Set the downloads directory

Determine the domain (see Phase 3 step 3.1). Create the downloads folder:
```bash
mkdir -p ~/Research/{domain}/{slug}/
```

Where `{slug}` = topic lowercased, spaces replaced with hyphens, special chars removed.

### 2.5 Generate all 5 output types

Run each generate command and parse the `artifact_id` from the JSON response:

```bash
notebooklm generate audio "Deep dive, cover all key concepts and mechanisms" -n {notebook_id} --json
notebooklm generate video "Explainer overview, clear and structured" -n {notebook_id} --json
notebooklm generate slide-deck -n {notebook_id} --json
notebooklm generate report --format study-guide -n {notebook_id} --json
notebooklm generate report --format briefing-doc -n {notebook_id} --json
```

### 2.6 Wait for each artifact, then download

For each artifact_id:
```bash
notebooklm artifact wait {artifact_id} -n {notebook_id} --timeout 600
```

Then download:
```bash
notebooklm download audio ~/Research/{domain}/{slug}/audio-overview.mp3 -n {notebook_id}
notebooklm download video ~/Research/{domain}/{slug}/video-overview.mp4 -n {notebook_id}
notebooklm download slide-deck ~/Research/{domain}/{slug}/slides.pdf -n {notebook_id}
notebooklm download slide-deck ~/Research/{domain}/{slug}/slides.pptx --format pptx -n {notebook_id}
notebooklm download report ~/Research/{domain}/{slug}/study-guide.md -n {notebook_id} -a {study_guide_artifact_id}
notebooklm download report ~/Research/{domain}/{slug}/report.md -n {notebook_id} -a {briefing_doc_artifact_id}
```

### 2.7 Get the notebook URL

```bash
notebooklm list --json
```

Find the entry matching `notebook_id` and extract its `url` field.

---

## Phase 3 — Obsidian Note

### 3.1 Classify the domain
Based on the topic, freely determine the best single-word or short domain name for the folder (e.g., Finance, Technology, Biology, History, Psychology). Use your judgment — no fixed list.

### 3.2 Build the sources JSON
Format the curated sources list as a JSON array for the CLI argument:
```
'[["Title 1", "https://url1.com"], ["Title 2", "https://url2.com"], ...]'
```

### 3.3 Generate tags
Create 3–6 concise lowercase tags that describe the topic's domain, subtopic, and key themes. Example for "Dark Pool Trading": `trading, finance, markets, institutional, liquidity`

### 3.4 Write the Obsidian note

```bash
cd "/Users/robertliu/Documents/Claude Code Projects/research-agent/src"
python obsidian_writer.py \
  --vault "/Users/robertliu/Library/Mobile Documents/iCloud~md~obsidian/Documents/Rob's Valut/Research" \
  --topic "{topic}" \
  --domain "{domain}" \
  --summary "{2-3 sentence plain-English summary of the topic}" \
  --tags "{tag1},{tag2},{tag3}" \
  --concepts "{concept1},{concept2},{concept3}" \
  --sources '{sources_json}' \
  --notebook-url "{notebook_url}" \
  --downloads-dir "~/Research/{domain}/{slug}/"
```

The script will:
- Create the domain folder if it doesn't exist
- Write the note to `Research/{domain}/{slug}.md`
- Inject backlinks into all existing notes in the same domain folder
- Print the note path on success

---

## Phase 4 — Completion Report

Print a summary to the terminal:

```
✅ Research complete: {topic}

📓 NotebookLM notebook: {notebook_url}
📁 Obsidian note: Research/{domain}/{slug}.md
📥 Downloads saved to: ~/Research/{domain}/{slug}/
   • audio-overview.mp3
   • video-overview.mp4
   • slides.pdf / slides.pptx
   • study-guide.md
   • report.md
⏱  Total time: {elapsed}
```

---

## Error Handling

| Situation | Action |
|---|---|
| `notebooklm status` shows auth error | Stop. Tell user: "Run `notebooklm login` and try again." |
| A source URL is broken or paywalled | Log: "Skipping [url] — unreachable". Continue with remaining sources. |
| Fewer than 5 valid sources found | Warn: "Only found {n} sources. Continue? (y/n)" and wait. |
| `notebooklm artifact wait` times out | Log: "Timeout waiting for {type}. Skipping download." Note it in the completion report. |
| `obsidian_writer.py` fails | Print the Python error. Tell user: "Note writing failed — check the vault path and try running the command manually." |
