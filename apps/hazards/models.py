"""
Hazards App - Data Models

Purpose: Manage baseline MDRRMO hazards and crowdsourced reports.

Mobile Integration Notes:
- baseline_hazards: Cached on mobile device (Hive/SQLite)
- crowdsourced_reports: Submitted from mobile, queued when offline
- version field: Enables incremental delta sync
"""

from django.db import models
import uuid


class BaselineHazard(models.Model):
    """
    Trusted hazard data from MDRRMO Bulan.
    
    Characteristics:
    - Pre-validated (no further verification needed)
    - Cached locally on mobile app
    - Updated through periodic sync
    """
    
    # Hazard type choices
    HAZARD_TYPES = [
        ('flood_prone', 'Flood-Prone Area'),
        ('cracked_road', 'Cracked Road'),
        ('impassable_road', 'Impassable Road'),
        ('falling_trees', 'High Risk of Falling Trees'),
        ('manhole_hazard', 'Manhole Hazard'),
        ('landslide_risk', 'Landslide Risk'),
        ('bridge_damage', 'Bridge Damage'),
        ('debris_obstruction', 'Debris Obstruction'),
        ('other', 'Other Hazard'),
    ]
    
    SEVERITY_LEVELS = [
        ('LOW', 'Low Risk'),
        ('MEDIUM', 'Medium Risk'),
        ('HIGH', 'High Risk'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Location
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    
    # Hazard details
    hazard_type = models.CharField(max_length=50, choices=HAZARD_TYPES)
    severity = models.CharField(max_length=20, choices=SEVERITY_LEVELS)
    description = models.TextField(blank=True)
    
    # Source & verification
    source = models.CharField(max_length=50, default='MDRRMO_BULAN')
    verified_by = models.CharField(max_length=100, help_text="MDRRMO official name")
    verified_at = models.DateTimeField()
    
    # Status
    active = models.BooleanField(default=True, help_text="False if hazard resolved")
    
    # Versioning (for mobile sync)
    version = models.IntegerField(db_index=True, help_text="Increments on any change")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'baseline_hazards'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['latitude', 'longitude'], name='idx_baseline_geo'),
            models.Index(fields=['version'], name='idx_baseline_version'),
            models.Index(fields=['hazard_type'], name='idx_baseline_type'),
        ]
    
    def __str__(self):
        return f"{self.get_hazard_type_display()} - {self.severity} ({self.latitude}, {self.longitude})"


class CrowdsourcedReport(models.Model):
    """
    User-submitted hazard reports from mobile app.
    
    Flow:
    1. User submits via long-press on map
    2. Naive Bayes validation
    3. Consensus scoring (if multiple reports)
    4. MDRRMO review
    5. If approved → becomes BaselineHazard
    """
    
    REVIEW_STATUS_CHOICES = [
        ('PENDING', 'Pending Review'),
        ('APPROVED', 'Approved by MDRRMO'),
        ('REJECTED', 'Rejected'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Submitter info
    device_id = models.CharField(max_length=100, help_text="Anonymized device identifier")
    
    # Location
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    
    # Hazard details
    hazard_type = models.CharField(max_length=50, choices=BaselineHazard.HAZARD_TYPES)
    description = models.TextField()
    
    # Timestamps
    reported_at = models.DateTimeField(help_text="User's device time")
    received_at = models.DateTimeField(auto_now_add=True, help_text="Server receipt time")
    
    # Validation scores (computed by validation module)
    naive_bayes_score = models.DecimalField(
        max_digits=3, 
        decimal_places=2, 
        null=True, 
        blank=True,
        help_text="0.00 - 1.00"
    )
    naive_bayes_confidence = models.CharField(
        max_length=20, 
        choices=[('LOW', 'Low'), ('MEDIUM', 'Medium'), ('HIGH', 'High')],
        null=True,
        blank=True
    )
    consensus_score = models.DecimalField(
        max_digits=3, 
        decimal_places=2, 
        null=True, 
        blank=True,
        help_text="0.00 - 1.00"
    )
    consensus_count = models.IntegerField(
        default=1, 
        help_text="Number of supporting reports"
    )
    
    # MDRRMO review
    review_status = models.CharField(
        max_length=20, 
        choices=REVIEW_STATUS_CHOICES, 
        default='PENDING',
        db_index=True
    )
    reviewed_by = models.CharField(max_length=100, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True)
    
    # Media metadata (actual files handled separately)
    has_photo = models.BooleanField(default=False)
    has_video = models.BooleanField(default=False)
    media_references = models.JSONField(
        default=list, 
        help_text="Array of file keys/URLs"
    )
    
    class Meta:
        db_table = 'crowdsourced_reports'
        ordering = ['-received_at']
        indexes = [
            models.Index(fields=['latitude', 'longitude'], name='idx_crowdsourced_geo'),
            models.Index(fields=['review_status'], name='idx_review_status'),
            models.Index(fields=['reported_at'], name='idx_reported_at'),
            models.Index(fields=['device_id'], name='idx_device_id'),
        ]
    
    def __str__(self):
        return f"Report {self.id} - {self.get_hazard_type_display()} ({self.review_status})"
