"""
recommendations/views.py

POST /api/recommendations/
Accepts survey JSON, runs the AI agent, returns story recommendations.
"""

import asyncio

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import SurveySerializer, RecommendationResponseSerializer
from .agent import get_story_recommendations


class StoryRecommendationView(APIView):
    """
    POST /api/recommendations/

    Request body:
    {
        "age": 7,
        "language": "لهجة كويتية",
        "storyTypes": ["الصداقة", "المدرسة"],
        "mood": "هادئة وعاطفية",
        "characterType": "لا فرق"
    }

    Response 200:
    {
        "recommendations": [
            {
                "story_id": "5",
                "story_title": "طالب جديد",
                "match_score_percentage": 92,
                "reason_for_recommendation_arabic": "..."
            },
            ...
        ],
        "fallback_used": false
    }
    """

    def post(self, request):
        # 1. Validate incoming survey data
        survey_serializer = SurveySerializer(data=request.data)
        if not survey_serializer.is_valid():
            return Response(
                {"error": "Invalid survey data.", "details": survey_serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        survey_data = survey_serializer.validated_data

        # 2. Run the async agent inside the sync Django view
        try:
            result = asyncio.run(get_story_recommendations(survey_data))
        except ValueError as exc:
            # Agent returned unparseable output
            return Response(
                {"error": "Agent returned an invalid response.", "details": str(exc)},
                status=status.HTTP_502_BAD_GATEWAY,
            )
        except Exception as exc:
            # Network / OpenAI / SDK error
            return Response(
                {"error": "Story recommendation service is unavailable.", "details": str(exc)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        # 3. Validate and serialize the agent output
        response_serializer = RecommendationResponseSerializer(data=result)
        if not response_serializer.is_valid():
            return Response(
                {
                    "error": "Agent response did not match expected schema.",
                    "details": response_serializer.errors,
                    "raw": result,
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response(response_serializer.validated_data, status=status.HTTP_200_OK)
