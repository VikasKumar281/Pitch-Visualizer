# 🖼 Pitch Visualizer

> **Paste a narrative text → get a multi-panel visual storyboard, powered by AI.**

---

## Overview

The Pitch Visualizer deconstructs any narrative text into a sequence of visual scenes:

1. **Narrative Segmentation** — NLTK tokenises the text into logical scenes (3–8 panels)
2. **LLM Prompt Engineering** — GPT-4o-mini transforms each plain sentence into a rich, visually descriptive image prompt (falls back to a rule-based enhancer if no API key)
3. **Image Generation** — DALL-E 3 (or Stability AI) generates a unique image per panel (falls back to colourful SVG placeholders)
4. **Dynamic Storyboard** — panels appear one by one in the web UI; a printable full-page storyboard is also available

---

## Features

| Feature | Status |
|---------|--------|
| Narrative segmentation | ✅ NLTK + regex fallback |
| Intelligent prompt engineering | ✅ GPT-4o-mini LLM (Bonus) |
| Image generation | ✅ DALL-E 3 / Stability AI |
| No-key fallback | ✅ SVG gradient placeholders |
| User-selectable visual styles | ✅ Bonus (6 styles) |
| Dynamic panel-by-panel UI | ✅ Bonus |
| Printable full storyboard page | ✅ |

### Style Presets

| Style | Description |
|-------|-------------|
| `cinematic` | Dramatic lighting, shallow DOF, 8K |
| `digital_art` | Vibrant concept art, Artstation quality |
| `watercolor` | Soft pastel watercolour illustration |
| `photorealistic` | Professional photography, natural lighting |
| `comic` | Graphic novel, bold outlines, flat colours |
| `minimalist` | Clean flat design, white background |

---

## Tech Stack

| Layer | Library |
|-------|---------|
| Web framework | Flask |
| Text segmentation | NLTK `sent_tokenize` |
| Prompt engineering | OpenAI GPT-4o-mini |
| Image generation (primary) | OpenAI DALL-E 3 |
| Image generation (alt) | Stability AI v1.6 |
| Templating | Jinja2 (built into Flask) |

---

## Setup & Run

```bash
# 1. Unzip / clone the project
cd pitch_visualizer

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure API keys (optional but recommended)
cp .env.example .env
# Edit .env and paste your OPENAI_API_KEY
# The app runs without any key — images will be colourful SVG placeholders

# 5. Run
python app.py
```

Open **http://127.0.0.1:5001** in your browser.

---

## API Endpoint

### `POST /generate`

**Request**

```json
{
  "text":  "Sarah was struggling with spreadsheets. She found our platform...",
  "style": "cinematic"
}
```

**Response**

```json
{
  "success": true,
  "style":   "cinematic",
  "count":   4,
  "scenes": [
    {
      "index":      1,
      "text":       "Sarah was struggling with spreadsheets.",
      "word_count": 6,
      "prompt":     "A frustrated professional at a cluttered desk surrounded by stacked spreadsheets and sticky notes, dramatic overhead lighting, cinematic photography, 8K ultra-detailed",
      "image_file": "scene_a1b2c3.png",
      "image_url":  "/static/images/scene_a1b2c3.png"
    },
    ...
  ]
}
```

### `GET /storyboard?data=<json>&style=<style>`

Renders a clean, printable HTML storyboard page.

---

## Design Choices

### Narrative Segmentation

NLTK's `sent_tokenize` handles edge cases like abbreviations (`Dr.`, `U.S.`) that naive punctuation splitting misses. If the text produces fewer than 3 sentences, the longest sentence is split on commas/semicolons until we reach the minimum. If it produces more than 8, sentences are merged in groups.

### Prompt Engineering Strategy

Each sentence is sent to GPT-4o-mini with a system prompt instructing it to:
- Describe characters, setting, mood, lighting, and composition
- Append style keywords from the user-chosen style preset
- Stay under 120 words for cost and compatibility

The **rule-based fallback** applies emotion-keyword heuristics and appends the style suffix deterministically — no API call needed.

### Visual Consistency

To keep a consistent look across panels, every generated prompt ends with the same **style suffix** string. This anchors all DALL-E calls to the same aesthetic vocabulary (e.g., `cinematic photography, dramatic lighting, shallow depth of field, 8K, ultra-detailed`).

---

## Project Structure

```
pitch_visualizer/
├── app.py                 # Flask routes
├── segmenter.py           # NLTK narrative segmentation
├── prompt_engineer.py     # LLM / rule-based prompt refinement
├── image_generator.py     # DALL-E 3 / Stability AI / SVG fallback
├── templates/
│   ├── index.html         # Main web UI
│   └── storyboard.html    # Printable storyboard page
├── static/
│   └── images/            # Generated images (auto-created)
├── .env.example           # API key template
├── requirements.txt
└── README.md
```
