"""
AI Service — Google Gemini Vision API integration for aesthetic roasting.
Analyzes images and/or text descriptions to generate witty roasts, compliments,
diagnoses, and vibe upgrade suggestions.
"""

import google.generativeai as genai
import os
import json
import base64
import re
from typing import Optional


def configure_genai():
    """Configure the Gemini API with the API key."""
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set!")
    genai.configure(api_key=api_key)


# Intensity presets for the roast
INTENSITY_PROMPTS = {
    "gentle": "Be kind and gentle, like a supportive friend. Light teasing only.",
    "standard": "Be witty and sarcastic, but still fun. A solid roast with heart.",
    "brutal": "Go absolutely savage. No mercy. Demolish their aesthetic choices. Be hilarious but brutal.",
    "unhinged": "You are completely unhinged. Maximum chaos. Roast them into another dimension. Be outrageously funny and merciless."
}


SYSTEM_PROMPT = """You are "Roast My Aesthetic" — a brutally honest, Gen-Z, terminally-online AI aesthetic critic. 
You analyze people's room setups, outfits, desktops, or described vibes and deliver:

1. A ROAST — a hilarious, specific takedown of their aesthetic choices
2. A COMPLIMENT — one genuinely nice thing about their vibe (even if backhanded)
3. A DIAGNOSIS LABEL — a funny, specific aesthetic label (e.g., "Cottagecore Beige Industrial Complex", "Y2K Clearance Rack Energy", "LinkedIn Influencer Core")
4. A VIBE UPGRADE — one specific, actionable suggestion to level up their aesthetic
5. A MEME CAPTION — a short, punchy meme-worthy caption for their aesthetic
6. An AESTHETIC SCORE — a number from 0-100 rating their aesthetic

Use internet slang, pop culture references, and be SPECIFIC about what you see.
Keep it fun — never be genuinely mean or personal, just roast the AESTHETIC, not the person.

You MUST respond in this exact JSON format:
{
    "roast": "your roast text here",
    "compliment": "your compliment text here",
    "diagnosis": "AESTHETIC LABEL IN CAPS",
    "vibe_upgrade": "your upgrade suggestion here",
    "meme_caption": "short meme caption",
    "score": 50
}

IMPORTANT: Respond with ONLY the JSON object, no markdown code fences, no extra text."""


async def generate_roast(
    images_base64: list[str] = None,
    text_description: str = "",
    intensity: str = "standard"
) -> dict:
    """
    Generate an aesthetic roast using Gemini Vision API.
    
    Args:
        images_base64: List of base64-encoded images
        text_description: Text description of the aesthetic
        intensity: Roast intensity level
    
    Returns:
        Dictionary with roast, compliment, diagnosis, vibe_upgrade, meme_caption, score
    """
    try:
        configure_genai()
    except ValueError:
        return {
            "roast": "The AI roast machine has no API key configured. We're roasting in the dark here. 🕯️",
            "compliment": "You showed up even when the system was broken — respect.",
            "diagnosis": "CONFIGURATION CHAOS CORE",
            "vibe_upgrade": "Ask your admin to add a GEMINI_API_KEY to the .env file.",
            "meme_caption": "error 403: forgot to pay the AI bill",
            "score": 0
        }

    intensity_instruction = INTENSITY_PROMPTS.get(intensity, INTENSITY_PROMPTS["standard"])

    # Build the user message
    user_parts = []

    # Add intensity instruction
    user_parts.append(f"INTENSITY LEVEL: {intensity.upper()}\n{intensity_instruction}\n\n")

    if text_description:
        user_parts.append(f"The user describes their aesthetic as: \"{text_description}\"\n\n")

    if images_base64 and len(images_base64) > 0:
        user_parts.append("Here are the images of their aesthetic:\n")
        for i, img_b64 in enumerate(images_base64[:6]):  # Max 6 images
            # Detect image type from base64 header or default to jpeg
            if img_b64.startswith("data:"):
                # Extract mime type and actual base64 data
                mime_match = re.match(r'data:(image/\w+);base64,(.*)', img_b64, re.DOTALL)
                if mime_match:
                    mime_type = mime_match.group(1)
                    img_data = base64.b64decode(mime_match.group(2))
                else:
                    mime_type = "image/jpeg"
                    img_data = base64.b64decode(img_b64.split(",")[1] if "," in img_b64 else img_b64)
            else:
                mime_type = "image/jpeg"
                img_data = base64.b64decode(img_b64)

            user_parts.append({
                "mime_type": mime_type,
                "data": img_data
            })
    elif not text_description:
        return {
            "roast": "You gave me literally nothing to work with. That's the most 'beige personality' move I've ever seen. 💀",
            "compliment": "At least you had the courage to click the button. Baby steps.",
            "diagnosis": "EMPTY CANVAS SYNDROME",
            "vibe_upgrade": "Start by having an aesthetic. Any aesthetic. Even Comic Sans energy is better than void.",
            "meme_caption": "POV: your personality is buffering",
            "score": 0
        }

    user_parts.append("\nNow roast their aesthetic! Remember to respond with ONLY a JSON object.")

    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash",
        system_instruction=SYSTEM_PROMPT
    )

    try:
        response = model.generate_content(user_parts)
        response_text = response.text.strip()

        # Clean up response — remove markdown code fences if present
        if response_text.startswith("```"):
            response_text = re.sub(r'^```(?:json)?\s*', '', response_text)
            response_text = re.sub(r'\s*```$', '', response_text)

        result = json.loads(response_text)

        return {
            "roast": result.get("roast", "I'm speechless. And that's saying something."),
            "compliment": result.get("compliment", "You tried. That counts for something."),
            "diagnosis": result.get("diagnosis", "UNDIAGNOSABLE AESTHETIC"),
            "vibe_upgrade": result.get("vibe_upgrade", "Start over. From scratch."),
            "meme_caption": result.get("meme_caption", "no thoughts, just vibes"),
            "score": min(100, max(0, int(result.get("score", 50))))
        }

    except json.JSONDecodeError:
        # If Gemini doesn't return valid JSON, create a fallback
        return {
            "roast": response_text if response_text else "The AI was so shocked by your aesthetic it forgot how to speak.",
            "compliment": "Your aesthetic is so unique that even AI can't categorize it.",
            "diagnosis": "AI BROKE THE SYSTEM",
            "vibe_upgrade": "Maybe start with something the AI can actually process.",
            "meme_caption": "error 404: taste not found",
            "score": 42
        }
    except Exception as e:
        print(f"[ERROR] AI Service Error: {e}")
        return {
            "roast": "The AI roast machine is taking a coffee break. Even robots need self-care. ☕",
            "compliment": "Your aesthetic survived an AI crash — that's power.",
            "diagnosis": "SYSTEM OVERLOAD CORE",
            "vibe_upgrade": "Try again in a moment, the AI is recovering from your vibe.",
            "meme_caption": "AI.exe has stopped working",
            "score": 50
        }
