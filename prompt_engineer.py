import os
import re

STYLE_PRESETS = {
    "cinematic": "cinematic photography, dramatic lighting, shallow depth of field, 8K, ultra-detailed",
    "digital_art": "vibrant digital art, concept art style, highly detailed, artstation trending",
    "watercolor": "delicate watercolor illustration, soft pastel tones, artistic brush strokes",
    "photorealistic": "photorealistic, professional photography, natural lighting, sharp focus",
    "comic": "graphic novel style, bold outlines, flat colors, comic book art",
    "minimalist": "clean minimalist design, white background, simple geometric shapes, flat illustration",
}

DEFAULT_STYLE = "cinematic"


def _enhance_with_llm(sentence: str, style: str, client) -> str:
    style_hint = STYLE_PRESETS.get(style, STYLE_PRESETS[DEFAULT_STYLE])

    system_prompt = (
        "You are an expert AI image prompt engineer. "
        "Convert the user's sentence into a single, highly detailed image generation prompt. "
        "Rules: "
        "1. Describe the scene visually — characters, setting, mood, lighting, composition. "
        "2. Add artistic style keywords at the end. "
        "3. Keep it under 120 words. "
        "4. Output ONLY the prompt, nothing else."
    )

    user_msg = (
        f'Sentence: "{sentence}"\n'
        f"Style: {style_hint}\n"
        "Generate the image prompt:"
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_msg},
        ],
        max_tokens=180,
        temperature=0.8,
    )

    return response.choices[0].message.content.strip()


_EMOTION_WORDS = {
    "happy": ["joyful", "smiling", "bright", "warm sunlight"],
    "excited": ["dynamic", "energetic", "vibrant colors", "motion blur"],
    "sad": ["somber", "grey tones", "melancholy", "rain"],
    "angry": ["intense", "dramatic shadows", "stormy", "red hues"],
    "surprised": ["wide-eyed", "dramatic light", "unexpected"],
    "worried": ["tense", "dark corners", "concerned expression"],
    "determined": ["focused", "strong posture", "clear horizon"],
}


def _rule_based_enhance(sentence: str, style: str) -> str:
    style_suffix = STYLE_PRESETS.get(style, STYLE_PRESETS[DEFAULT_STYLE])

    lowered = sentence.lower()
    modifiers = []

    for emotion, words in _EMOTION_WORDS.items():
        if any(e in lowered for e in [emotion]):
            modifiers.extend(words[:2])

    scene = re.sub(r"\s+", " ", sentence).strip().rstrip(".,!?")

    additions = "detailed background, professional composition, highly detailed"

    if modifiers:
        additions = ", ".join(modifiers) + ", " + additions

    prompt = f"{scene}, {additions}, {style_suffix}"

    return prompt


def engineer_prompts(scenes: list[dict], style: str = DEFAULT_STYLE) -> list[dict]:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()

    llm_client = None

    if api_key:
        try:
            from openai import OpenAI
            llm_client = OpenAI(api_key=api_key)
            print("[PromptEngineer] Using OpenAI GPT-4o-mini for prompt refinement.")
        except ImportError:
            print("[PromptEngineer] openai package not installed. Using rule-based fallback.")
    else:
        print("[PromptEngineer] OPENAI_API_KEY not set. Using rule-based prompt enhancement.")

    enriched = []

    for scene in scenes:
        text = scene["text"]

        try:
            if llm_client:
                prompt = _enhance_with_llm(text, style, llm_client)
            else:
                prompt = _rule_based_enhance(text, style)
        except Exception as e:
            print(f"[PromptEngineer] LLM call failed ({e}), using fallback.")
            prompt = _rule_based_enhance(text, style)

        enriched.append({**scene, "prompt": prompt})

    return enriched