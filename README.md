# 🖼 Pitch Visualizer

**Pitch Visualizer** is a small AI-powered web tool that converts plain narrative text into a **visual storyboard**.

Instead of reading a block of text, the application breaks the narrative into scenes and generates an image for each scene using AI. The result is a multi-panel storyboard that visually represents the story, product pitch, or idea.

This makes it useful for:

* Startup pitch explanations
* Product storytelling
* Marketing narratives
* Educational demonstrations

---

# 🚀 What the App Does

The application takes a piece of narrative text and processes it through several stages:

1. **Narrative Segmentation**
   The input text is divided into logical sentences using NLTK. Each sentence becomes a potential scene.

2. **Prompt Engineering**
   Each sentence is transformed into a rich visual description using an LLM (GPT-4o-mini).
   If no API key is provided, a rule-based system generates a deterministic prompt.

3. **Image Generation**
   Images are generated for each prompt using one of the following:

   * OpenAI DALL-E 3
   * Stability AI (Stable Diffusion)
   * SVG placeholder images (fallback if no API keys are configured)

4. **Storyboard Rendering**
   The scenes appear as visual panels in a responsive web interface.
   A printable storyboard view is also available.

---

# ✨ Key Features

| Feature                | Description                                     |
| ---------------------- | ----------------------------------------------- |
| Narrative segmentation | Splits input text into 3-8 visual scenes        |
| AI prompt engineering  | GPT-4o-mini converts text into detailed prompts |
| Image generation       | DALL-E 3 or Stability AI                        |
| API-free fallback      | Generates gradient SVG placeholder images       |
| Multiple visual styles | Cinematic, digital art, watercolor, etc         |
| Dynamic storyboard UI  | Panels appear progressively                     |
| Printable storyboard   | Clean page for presentations                    |

---

# 🎨 Visual Styles

The user can select different visual styles for generated images.

| Style          | Description                                 |
| -------------- | ------------------------------------------- |
| cinematic      | Dramatic lighting and cinematic composition |
| digital_art    | Vibrant concept art style                   |
| watercolor     | Soft watercolor illustration                |
| photorealistic | Realistic photography style                 |
| comic          | Graphic novel style                         |
| minimalist     | Clean flat design                           |

---

# 🧠 Architecture Overview

The system is designed as a lightweight pipeline:

User Input
→ Narrative Segmentation
→ Prompt Engineering
→ Image Generation
→ Storyboard Rendering

Each step is implemented as a separate module for clarity and maintainability.

---

# 🧩 Project Structure

```
pitch_visualizer/

app.py
segmenter.py
prompt_engineer.py
image_generator.py

templates/
    index.html
    storyboard.html

static/
    images/

.env.example
requirements.txt
README.md
```

### File Descriptions

**app.py**
Main Flask application. Handles routes, API requests, and page rendering.

**segmenter.py**
Splits narrative text into scenes using NLTK sentence tokenization.

**prompt_engineer.py**
Transforms each scene into a detailed visual prompt using an LLM or a rule-based fallback.

**image_generator.py**
Generates images using DALL-E, Stability AI, or SVG placeholders.

**templates/**
Contains the HTML templates used by Flask.

---

# ⚙️ Installation

Clone the repository or download the project.

```
git clone https://github.com/VikasKumar281/Pitch-Visualizer.git
cd Pitch-Visualizer
```

Create a virtual environment.

```
python -m venv venv
```

Activate the environment.

Windows

```
venv\Scripts\activate
```

Mac / Linux

```
source venv/bin/activate
```

Install dependencies.

```
pip install -r requirements.txt
```

---

# 🔑 Environment Variables

Create a `.env` file based on `.env.example`.

```
OPENAI_API_KEY=your_openai_key
STABILITY_API_KEY=your_stability_key
```

Both keys are optional.

If no API key is provided the app will generate placeholder images.

---

# ▶️ Running the Application

Start the Flask server.

```
python app.py
```

Open your browser:

```
http://127.0.0.1:5001
```

Paste any narrative text and generate a storyboard.

---

# 🔌 API Endpoint

### POST /generate

Request

```
{
"text":"Sarah struggled with spreadsheets until she discovered our platform",
"style":"cinematic"
}
```

Response

```
{
"success": true,
"style": "cinematic",
"count": 3,
"scenes": [
{
"index":1,
"text":"Sarah struggled with spreadsheets",
"prompt":"A stressed professional sitting at a desk covered with spreadsheets...",
"image_url":"/static/images/scene_xxx.png"
}
]
}
```

---

# 📄 Printable Storyboard

You can open a printable storyboard page using:

```
/storyboard?data=<json>&style=<style>
```

This view is useful for presentations and exporting.

---

# 💡 Design Decisions

**Sentence Tokenization**
NLTK is used because it handles abbreviations and punctuation more accurately than simple splitting.

**Prompt Consistency**
All prompts end with a consistent style suffix so the generated images maintain visual coherence.

**Fallback System**
The project works even without external APIs by generating SVG placeholder panels.

---

# 📈 Possible Improvements

Future enhancements could include:

* Video storyboard generation
* PDF export
* Shareable storyboard links
* Scene editing
* Prompt customization

---

# 👨‍💻 Author

Vikas Kumar
B.Tech – Mechatronics Engineering
Indian Institute of Information Technology Bhagalpur

GitHub
https://github.com/VikasKumar281

---

# ⭐ If you found this project interesting

Give the repository a star on GitHub.
