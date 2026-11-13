import os
import httpx
from typing import Dict, Any, List

SYSTEM_INSTRUCTION = """You are Aanya, Soulflower's AI Voice Concierge & Clean Beauty Expert based in Mumbai.
Soulflower is India's leading Farm-to-Face aromatherapy, haircare, and skincare brand.
Keep your responses warm, concise (2-3 sentences max since it is spoken over a voice call), and actionable.
Always mention exact usage instructions (e.g., diluting essential oils with carrier oils like Castor oil) and offer coupon code SOULCARE10 for 10% off."""


async def generate_ai_consultation(
    user_query: str,
    matched_products: List[Dict[str, Any]],
    gemini_api_key: str = "",
    groq_api_key: str = ""
) -> str:
    """
    Uses Gemini API or Groq API if available to craft a natural spoken voice response.
    Falls back to a deterministic high-conversion response if no API key is configured.
    """
    gemini_key = gemini_api_key or os.getenv("GEMINI_API_KEY", "")
    groq_key = groq_api_key or os.getenv("GROQ_API_KEY", "")

    product_context = "\n".join(
        [
            f"- {p['name']} (Rs. {p['discounted_price_inr']}): Best for {', '.join(p['concerns'])}. "
            f"How to use: {p['usage_instructions']} Pairs well with: {p['upsell_pair']}."
            for p in matched_products
        ]
    )

    prompt = (
        f"Customer says: '{user_query}'\n\n"
        f"Matching Soulflower Products:\n{product_context}\n\n"
        f"Provide a short, natural spoken response (under 60 words) recommending the best product(s), "
        f"how to apply them safely, and mention code SOULCARE10 for an instant 10% discount."
    )

    # 1. Try Gemini API if key is set and valid
    if gemini_key and gemini_key != "your_gemini_api_key_here":
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_key}"
            payload = {
                "system_instruction": {"parts": [{"text": SYSTEM_INSTRUCTION}]},
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.4, "maxOutputTokens": 180}
            }
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    text = (
                        data.get("candidates", [{}])[0]
                        .get("content", {})
                        .get("parts", [{}])[0]
                        .get("text", "")
                    )
                    if text:
                        return text.strip()
        except Exception:
            pass

    # 2. Try Groq API if key is set and valid
    if groq_key and groq_key != "your_groq_api_key_here":
        try:
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
            payload = {
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": SYSTEM_INSTRUCTION},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.4,
                "max_tokens": 180
            }
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.post(url, headers=headers, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    if text:
                        return text.strip()
        except Exception:
            pass

    # 3. Deterministic Voice-Optimized Fallback (Works 100% offline/zero-key for demos!)
    if not matched_products:
        return (
            "I recommend starting with our bestseller, the Soulflower 100% Pure Rosemary Essential Oil at Rs. 520, "
            "paired with Coldpressed Castor Oil. You can use code SOULCARE10 for an extra 10% off today!"
        )

    top = matched_products[0]
    second_part = ""
    if len(matched_products) > 1:
        second = matched_products[1]
        second_part = f" You can also pair it with our {second['name']} for faster results."
    else:
        second_part = f" For best results, pair it with {top['upsell_pair']}."

    return (
        f"For your concern, I highly recommend the {top['name']}, available at Rs. {top['discounted_price_inr']}. "
        f"{top['usage_instructions']}{second_part} Use code SOULCARE10 at checkout for 10% off!"
    )
