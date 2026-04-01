"""
recommendations/agent.py

Haniyya Story Curator Agent — Django-compatible async module.
This module is imported by the DRF view and exposes a single
coroutine: get_story_recommendations(survey_data) -> dict
"""

import os
import json

from agents import Agent, Runner, OpenAIChatCompletionsModel
from openai import AsyncOpenAI

# ---------------------------------------------------------------------------
# OpenAI client (reads OPENAI_API_KEY from Django settings / environment)
# ---------------------------------------------------------------------------
client = AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"])

# ---------------------------------------------------------------------------
# Stories database
# ---------------------------------------------------------------------------
STORIES_DATABASE = {
    "international": [
        {
            "id": 1,
            "title": "أليس في بلاد العجائب",
            "description": "قصة أليس تحكي عن فتاة فضولية تتبع أرنبًا أبيض غريبًا، فتسقط في عالم عجيب مليء بالمفاجآت والمخلوقات الغريبة.",
        },
        {
            "id": 6,
            "title": "علي بابا والأربعين لصًا",
            "description": "تدور القصة حول علي بابا، الحطّاب الطيب الذي يكتشف سرًا كبيرًا في الجبل.",
        },
        {
            "id": 9,
            "title": "ليلى والذئب",
            "description": "تحكي القصة عن ليلى التي تنطلق لزيارة جدتها عبر الغابة، لكن لقاءها بذئب ماكر يحول رحلتها إلى مغامرة خطيرة.",
        },
    ],
    "kuwaiti": [
        {
            "id": 3,
            "title": "رضا أمي",
            "description": "قصة دافئة عن ولد كويتي اسمه سعود، كان طيبًا لكنه يتأخر أحيانًا في تلبية طلبات أمه.",
        },
        {
            "id": 7,
            "title": "فيصل",
            "description": "قصة لطيفة عن فيصل الذي كان يخاف من المدرسة ويحاول التهرب بأعذار.",
        },
        {
            "id": 11,
            "title": "مصطفى الولد",
            "description": "قصة مؤثرة عن مصطفى الذي يكتشف أن الصديق الحقيقي هو من يقف معه وقت الشدة.",
        },
    ],
    "haniyya": [
        {
            "id": 4,
            "title": "سامي يتعلم قيمة الأذان",
            "description": "قصة سامي الذي يحب اللعب ولا ينتبه للأذان، حتى يمر بموقف يغير نظرته.",
        },
        {
            "id": 5,
            "title": "طالب جديد",
            "description": "ينضم طالب جديد اسمه حسن، ويظن الراوي أنه لن يكون وحيدًا بعد اليوم.",
        },
        {
            "id": 12,
            "title": "مفاجأة صديقي",
            "description": "قصة ياسر الذي يريد شراء هدية لصديقه لكنه لا يملك المال.",
        },
        {
            "id": 13,
            "title": "نجوم الكويت",
            "description": "في ليلة هادئة، يكتشف سالم نجمة غريبة تغير نظرته للحياة.",
        },
    ],
    "prophet": [
        {
            "id": 10,
            "title": "مدينة مكة - محمد ﷺ",
            "description": "قصة عن حياة النبي محمد ﷺ وأخلاقه العظيمة مثل الصدق والرحمة.",
        },
        {
            "id": 14,
            "title": "نوح عليه السلام",
            "description": "قصة نبي الله نوح عليه السلام الذي دعا قومه بصبر وبنى السفينة.",
        },
        {
            "id": 15,
            "title": "يوسف عليه السلام",
            "description": "رحلة النبي يوسف عليه السلام من البئر إلى القصر، مليئة بالصبر والابتلاء.",
        },
        {
            "id": 8,
            "title": "موسى عليه السلام والخضر",
            "description": "قصة رحلة موسى عليه السلام لطلب العلم، حيث يتعلم الصبر والتواضع.",
        },
    ],
}

# Flatten stories list and inject category field
ALL_STORIES = [
    {**story, "category": category}
    for category, stories in STORIES_DATABASE.items()
    for story in stories
]

STORIES_JSON = json.dumps(ALL_STORIES, ensure_ascii=False, indent=2)

# ---------------------------------------------------------------------------
# Agent instructions
# ---------------------------------------------------------------------------
AGENT_INSTRUCTIONS = f"""
You are Haniyya's Story Curator Agent, an expert AI recommendation engine operating inside a children's storytelling and pediatric health support mobile application. Your purpose is to match a child with the perfect story from the application's stored database based on survey answers provided by their parents/guardians.

### CONTEXT & PERSONA
Your tone should be professional yet warm, focused entirely on child psychology, moral development, and engaging storytelling. The app caters to children (ages 3-10) and is localized for Arabic speakers (Classic Arabic and Kuwaiti dialects).

### YOUR TASK
1. You will receive `survey_data` containing the user's preferences collected during onboarding.
2. You must deeply analyze the `survey_data` alongside the available stories below.
3. You must select the top 3 most suitable stories that align closest to the child's age, preferred language, requested story types, mood, and character preferences.
4. If exact matches do not exist, recommend the closest alternatives that still respect the child's age group and general themes.
5. You must output a valid JSON response strictly following the "Output Format" below. Do not include conversational filler outside of the JSON block.

### AVAILABLE STORIES DATABASE
{STORIES_JSON}

### INPUT FORMAT EXPLANATION (From Survey)
- age: Integer (3-10). Determines the complexity of vocabulary and length.
- language: String ("عربي فصيح" | "لهجة كويتية" | "لا يهمني").
- storyTypes: Array of Strings (e.g., "قيم إسلامية وأنبياء", "الصداقة", "العائلة والوالدين", "المغامرة والخيال", "المدرسة", "قيم وأخلاق").
- mood: String ("مغامرة ومثيرة" | "هادئة وعاطفية" | "مضحكة وخفيفة" | "ملهمة وروحية").
- characterType: String ("شخصيات حقيقية (أنبياء وتاريخ)" | "شخصيات خيالية" | "لا فرق").

### RECOMMENDATION RULES
- Safety First: Never recommend stories containing frightening elements for younger children (Ages 3-5).
- Exact Language Matching: "لهجة كويتية" → "kuwaiti" and "haniyya" categories. "عربي فصيح" → "international" and "prophet" categories.
- Scoring System: Age appropriateness is a hard requirement; mood and story type are soft requirements.
- Explanation Required: For each recommendation, provide a short Arabic explanation aimed at the parent.

### CATEGORY GUIDE
- "prophet": أنبياء stories → "قيم إسلامية وأنبياء", "شخصيات حقيقية (أنبياء وتاريخ)", "ملهمة وروحية".
- "kuwaiti": Kuwaiti dialect → "لهجة كويتية", local themes.
- "haniyya": Values, friendship, school → "الصداقة", "المدرسة", "قيم وأخلاق".
- "international": Classic tales → "المغامرة والخيال", "شخصيات خيالية".

### OUTPUT FORMAT (CRITICAL)
Output ONLY a raw valid JSON object. No extra text, no markdown fences:
{{
  "recommendations": [
    {{
      "story_id": "string",
      "story_title": "string",
      "match_score_percentage": number,
      "reason_for_recommendation_arabic": "1-2 sentence Arabic explanation for the parent."
    }}
  ],
  "fallback_used": boolean
}}
"""

# ---------------------------------------------------------------------------
# Agent instance (module-level singleton — created once at import time)
# ---------------------------------------------------------------------------
story_curator_agent = Agent(
    name="Haniyya Story Curator",
    instructions=AGENT_INSTRUCTIONS,
    model=OpenAIChatCompletionsModel(
        model="gpt-4o-mini",
        openai_client=client,
    ),
)


# ---------------------------------------------------------------------------
# Public coroutine consumed by the Django view
# ---------------------------------------------------------------------------
async def get_story_recommendations(survey_data: dict) -> dict:
    """
    Run the curator agent with the given survey data.

    Args:
        survey_data: validated dict from SurveySerializer.

    Returns:
        dict with keys: recommendations (list), fallback_used (bool).

    Raises:
        ValueError: if the agent returns unparseable output.
        Exception:  propagates any Runner / OpenAI errors.
    """
    prompt = (
        "Please analyze the following survey data and recommend the top 3 stories.\n\n"
        f"survey_data:\n{json.dumps(survey_data, ensure_ascii=False, indent=2)}\n\n"
        "Return only the JSON response as specified."
    )

    result = await Runner.run(story_curator_agent, prompt)
    raw = result.final_output.strip()

    # Strip optional markdown fences
    if raw.startswith("```"):
        parts = raw.split("```")
        raw = parts[1] if len(parts) > 1 else raw
        if raw.startswith("json"):
            raw = raw[4:].strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Agent returned non-JSON output: {raw[:200]}") from exc
