"""
MDRRMO App - URL Configuration
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MDRRMOReviewViewSet

router = DefaultRouter()
router.register(r'review-queue', MDRRMOReviewViewSet, basename='mdrrmo-review')

urlpatterns = [
    path('', include(router.urls)),
]
