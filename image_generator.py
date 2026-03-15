import os
import uuid
import base64
import hashlib
import requests

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "static", "images")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def _generate_dalle(prompt: str, client, size: str = "1024x1024") -> str:
    response = client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size=size,
        quality="standard",
        n=1,
    )
    image_url = response.data[0].url

    img_data = requests.get(image_url, timeout=60).content
    filename = f"scene_{uuid.uuid4().hex[:10]}.png"
    filepath = os.path.join(OUTPUT_DIR, filename)

    with open(filepath, "wb") as f:
        f.write(img_data)

    return filename


def _generate_stability(prompt: str, api_key: str) -> str:
    url = "https://api.stability.ai/v1/generation/stable-diffusion-v1-6/text-to-image"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    body = {
        "text_prompts": [{"text": prompt, "weight": 1}],
        "cfg_scale": 7,
        "height": 512,
        "width": 512,
        "samples": 1,
        "steps": 30,
    }

    resp = requests.post(url, headers=headers, json=body, timeout=90)
    resp.raise_for_status()

    data = resp.json()
    img_b64 = data["artifacts"][0]["base64"]
    img_data = base64.b64decode(img_b64)

    filename = f"scene_{uuid.uuid4().hex[:10]}.png"
    filepath = os.path.join(OUTPUT_DIR, filename)

    with open(filepath, "wb") as f:
        f.write(img_data)

    return filename


_PALETTE = [
    ("#6366f1", "#a78bfa"),
    ("#f59e0b", "#fbbf24"),
    ("#10b981", "#34d399"),
    ("#ef4444", "#f87171"),
    ("#3b82f6", "#60a5fa"),
    ("#8b5cf6", "#c084fc"),
    ("#06b6d4", "#22d3ee"),
    ("#ec4899", "#f472b6"),
]


def _generate_placeholder(prompt: str, index: int) -> str:
    c1, c2 = _PALETTE[index % len(_PALETTE)]
    h = int(hashlib.md5(prompt.encode()).hexdigest()[:4], 16)
    angle = h % 180

    words = prompt[:80].split()
    lines = []
    current = ""

    for w in words:
        if len(current) + len(w) + 1 <= 28:
            current += (" " if current else "") + w
        else:
            lines.append(current)
            current = w

    if current:
        lines.append(current)

    lines = lines[:4]

    text_els = "".join(
        f'<text x="256" y="{260 + i*26}" text-anchor="middle" font-family="Arial,sans-serif" font-size="15" fill="white" opacity="0.85">{line}</text>'
        for i, line in enumerate(lines)
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
<defs>
<linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%" gradientTransform="rotate({angle},0.5,0.5)">
<stop offset="0%" stop-color="{c1}"/>
<stop offset="100%" stop-color="{c2}"/>
</linearGradient>
</defs>
<rect width="512" height="512" fill="url(#g)"/>
<circle cx="256" cy="200" r="80" fill="white" opacity="0.12"/>
<text x="256" y="215" text-anchor="middle" font-family="Arial,sans-serif" font-size="72" fill="white" opacity="0.25">🖼</text>
<rect x="40" y="240" width="432" height="200" rx="12" fill="black" opacity="0.3"/>
{text_els}
<text x="256" y="490" text-anchor="middle" font-family="Arial,sans-serif" font-size="11" fill="white" opacity="0.5">
[Placeholder — set API key to generate real images]
</text>
</svg>"""

    filename = f"scene_placeholder_{index+1}.svg"
    filepath = os.path.join(OUTPUT_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(svg)

    return filename


def generate_images(scenes: list[dict]) -> list[dict]:
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    stability_key = os.getenv("STABILITY_API_KEY", "").strip()

    openai_client = None

    if openai_key:
        try:
            from openai import OpenAI
            openai_client = OpenAI(api_key=openai_key)
            print("[ImageGenerator] Using DALL-E 3 for image generation.")
        except ImportError:
            print("[ImageGenerator] openai package not installed.")

    if not openai_client and stability_key:
        print("[ImageGenerator] Using Stability AI for image generation.")
    elif not openai_client:
        print("[ImageGenerator] No API key found. Using SVG placeholders.")

    enriched = []

    for i, scene in enumerate(scenes):
        prompt = scene.get("prompt", scene["text"])
        filename = None

        try:
            if openai_client:
                filename = _generate_dalle(prompt, openai_client)
            elif stability_key:
                filename = _generate_stability(prompt, stability_key)
        except Exception as e:
            print(f"[ImageGenerator] API call failed for scene {i+1}: {e}. Using placeholder.")
            filename = None

        if not filename:
            filename = _generate_placeholder(prompt, i)

        enriched.append({
            **scene,
            "image_file": filename,
            "image_url": f"/static/images/{filename}",
        })

    return enriched