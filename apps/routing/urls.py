"""
Routing App - URL Configuration
"""

from django.urls import path
from .views import RouteCalculationView, GraphVersionView

urlpatterns = [
    path('calculate/', RouteCalculationView.as_view(), name='calculate-route'),
    path('graph-version/', GraphVersionView.as_view(), name='graph-version'),
]
