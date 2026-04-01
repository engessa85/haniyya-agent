from django.urls import path
from .views import StoryRecommendationView

urlpatterns = [
    path("", StoryRecommendationView.as_view(), name="story-recommendations"),
]
