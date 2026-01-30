"""
Hazards App - URL Configuration
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BaselineHazardViewSet, CrowdsourcedReportViewSet

router = DefaultRouter()
router.register(r'baseline', BaselineHazardViewSet, basename='baseline-hazard')
router.register(r'report', CrowdsourcedReportViewSet, basename='crowdsourced-report')

urlpatterns = [
    path('', include(router.urls)),
]
