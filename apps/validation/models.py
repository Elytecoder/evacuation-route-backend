"""
Validation App - Data Models

Purpose: Store validation analysis results.

Algorithms:
1. Naive Bayes validation
2. Consensus scoring
"""

from django.db import models
import uuid


class ValidationScore(models.Model):
    """
    Detailed validation analysis per crowdsourced report.
    
    Stores:
    - Naive Bayes probability components
    - Contributing factors
    - Consensus details
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Link to report
    report = models.ForeignKey(
        'hazards.CrowdsourcedReport',
        on_delete=models.CASCADE,
        related_name='validation_scores'
    )
    
    # Naive Bayes components
    prior_probability = models.DecimalField(
        max_digits=3, 
        decimal_places=2,
        help_text="P(Valid) prior"
    )
    likelihood_score = models.DecimalField(
        max_digits=3, 
        decimal_places=2,
        help_text="P(Features|Valid)"
    )
    posterior_probability = models.DecimalField(
        max_digits=3, 
        decimal_places=2,
        help_text="P(Valid|Features) final"
    )
    
    # Contributing factors (flexible JSON)
    factors = models.JSONField(
        help_text="""
        Example: {
            "proximity_to_baseline": 0.85,
            "historical_frequency": 0.62,
            "type_plausibility": 0.91,
            "temporal_pattern": 0.74
        }
        """
    )
    
    # Consensus details
    nearby_reports_count = models.IntegerField(default=0)
    spatial_cluster_radius_meters = models.IntegerField(null=True, blank=True)
    temporal_window_hours = models.IntegerField(null=True, blank=True)
    
    # Metadata
    computed_at = models.DateTimeField(auto_now_add=True)
    model_version = models.CharField(
        max_length=20, 
        help_text="Track ML model version used"
    )
    
    class Meta:
        db_table = 'validation_scores'
        ordering = ['-computed_at']
        indexes = [
            models.Index(fields=['report'], name='idx_validation_report'),
        ]
    
    def __str__(self):
        return f"Validation for Report {self.report_id} - Score: {self.posterior_probability}"
