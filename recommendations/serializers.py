"""
recommendations/serializers.py
"""

from rest_framework import serializers

# ── Valid choices ──────────────────────────────────────────────────────────────

LANGUAGE_CHOICES = [
    ("عربي فصيح", "Classic Arabic"),
    ("لهجة كويتية", "Kuwaiti Dialect"),
    ("لا يهمني", "Don't care"),
]

STORY_TYPE_CHOICES = [
    "قيم إسلامية وأنبياء",
    "الصداقة",
    "العائلة والوالدين",
    "المغامرة والخيال",
    "المدرسة",
    "قيم وأخلاق",
]

MOOD_CHOICES = [
    ("مغامرة ومثيرة", "Adventure"),
    ("هادئة وعاطفية", "Calm & Emotional"),
    ("مضحكة وخفيفة", "Funny & Light"),
    ("ملهمة وروحية", "Inspiring & Spiritual"),
]

CHARACTER_TYPE_CHOICES = [
    ("شخصيات حقيقية (أنبياء وتاريخ)", "Real Characters"),
    ("شخصيات خيالية", "Fictional Characters"),
    ("لا فرق", "No Preference"),
]


# ── Input serializer ───────────────────────────────────────────────────────────

class SurveySerializer(serializers.Serializer):
    age = serializers.IntegerField(min_value=3, max_value=10)
    language = serializers.ChoiceField(choices=[c[0] for c in LANGUAGE_CHOICES])
    storyTypes = serializers.ListField(
        child=serializers.ChoiceField(choices=STORY_TYPE_CHOICES),
        min_length=1,
    )
    mood = serializers.ChoiceField(choices=[c[0] for c in MOOD_CHOICES])
    characterType = serializers.ChoiceField(choices=[c[0] for c in CHARACTER_TYPE_CHOICES])


# ── Output serializers (for documentation / response shaping) ─────────────────

class RecommendationItemSerializer(serializers.Serializer):
    story_id = serializers.CharField()
    story_title = serializers.CharField()
    match_score_percentage = serializers.IntegerField()
    reason_for_recommendation_arabic = serializers.CharField()


class RecommendationResponseSerializer(serializers.Serializer):
    recommendations = RecommendationItemSerializer(many=True)
    fallback_used = serializers.BooleanField()
