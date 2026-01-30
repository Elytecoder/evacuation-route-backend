"""
Mobile Sync App - Data Models

Purpose: Track mobile device sync status.
"""

from django.db import models
import uuid


class SyncMetadata(models.Model):
    """
    Track sync status per mobile device.
    """
    
    SYNC_STATUS_CHOICES = [
        ('SUCCESS', 'Success'),
        ('PARTIAL', 'Partial'),
        ('FAILED', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    device_id = models.CharField(
        max_length=100, 
        db_index=True,
        help_text="Anonymized device identifier"
    )
    
    # Sync versions (what device currently has)
    baseline_hazards_version = models.IntegerField(default=0)
    road_segments_version = models.IntegerField(default=0)
    
    # Sync status
    last_sync_at = models.DateTimeField(null=True, blank=True)
    sync_status = models.CharField(
        max_length=20, 
        choices=SYNC_STATUS_CHOICES,
        default='SUCCESS'
    )
    
    # Device info (for debugging)
    app_version = models.CharField(max_length=20, blank=True)
    os_version = models.CharField(max_length=50, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'sync_metadata'
        ordering = ['-last_sync_at']
        indexes = [
            models.Index(fields=['device_id'], name='idx_sync_device'),
        ]
        unique_together = [['device_id']]
    
    def __str__(self):
        return f"Sync {self.device_id} - Baseline v{self.baseline_hazards_version}, Roads v{self.road_segments_version}"
