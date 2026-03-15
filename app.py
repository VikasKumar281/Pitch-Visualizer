from flask import Flask, request, jsonify, render_template, send_from_directory
import os
import json
import traceback

from segmenter import segment_narrative
from prompt_engineer import engineer_prompts, STYLE_PRESETS, DEFAULT_STYLE
from image_generator import generate_images

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


@app.route("/")
def index():
    styles = list(STYLE_PRESETS.keys())
    return render_template("index.html", styles=styles, default_style=DEFAULT_STYLE)


@app.route("/generate", methods=["POST"])
def generate():
    data = request.get_json(force=True, silent=True) or {}
    text = (data.get("text") or "").strip()
    style = (data.get("style") or DEFAULT_STYLE).strip()

    if not text:
        return jsonify({"error": "No text provided."}), 400
    if len(text) > 5000:
        return jsonify({"error": "Text too long (max 5000 characters)."}), 400
    if style not in STYLE_PRESETS:
        style = DEFAULT_STYLE

    try:
        scenes = segment_narrative(text)
        scenes = engineer_prompts(scenes, style=style)
        scenes = generate_images(scenes)

        return jsonify({
            "success": True,
            "style": style,
            "scenes": scenes,
            "count": len(scenes),
        })

    except Exception as exc:
        traceback.print_exc()
        return jsonify({"error": str(exc)}), 500


@app.route("/storyboard")
def storyboard():
    scenes_json = request.args.get("data", "[]")
    try:
        scenes = json.loads(scenes_json)
    except Exception:
        scenes = []
    style = request.args.get("style", DEFAULT_STYLE)
    return render_template("storyboard.html", scenes=scenes, style=style)


@app.route("/static/images/<path:filename>")
def serve_image(filename):
    img_dir = os.path.join(app.root_path, "static", "images")
    return send_from_directory(img_dir, filename)


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    print("=" * 60)
    print("  🖼  Pitch Visualizer  –  http://127.0.0.1:5001")
    print("=" * 60)
    openai_key = os.getenv("OPENAI_API_KEY", "")
    stability_key = os.getenv("STABILITY_API_KEY", "")
    if openai_key:
        print("  ✅ OPENAI_API_KEY detected – DALL-E 3 enabled")
    elif stability_key:
        print("  ✅ STABILITY_API_KEY detected – Stability AI enabled")
    else:
        print("  ⚠  No image API key set – using SVG placeholders")
        print("     Set OPENAI_API_KEY or STABILITY_API_KEY in .env")
    print("=" * 60)
    app.run(debug=True, host="0.0.0.0", port=5001)