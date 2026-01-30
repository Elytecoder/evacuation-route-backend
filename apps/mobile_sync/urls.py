"""
Mobile Sync App - URL Configuration
"""

from django.urls import path
from .views import BootstrapSyncView, DeltaSyncView, SyncStatusView

urlpatterns = [
    path('bootstrap/', BootstrapSyncView.as_view(), name='bootstrap-sync'),
    path('delta/', DeltaSyncView.as_view(), name='delta-sync'),
    path('status/', SyncStatusView.as_view(), name='sync-status'),
]
