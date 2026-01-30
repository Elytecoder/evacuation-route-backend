"""
Risk Prediction App - Data Models

Purpose: Store training data and model metadata for Random Forest predictor.
"""

from django.db import models
import uuid


class TrainingData(models.Model):
    """
    Historical data for ML model training.
    
    Each record represents a road segment with features + ground truth risk.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Reference to road segment
    segment_id = models.UUIDField(db_index=True, help_text="FK to road_segments (not enforced)")
    
    # FEATURES (Input to Random Forest)
    
    # Hazard proximity features
    hazard_proximity = models.DecimalField(
        max_digits=3, 
        decimal_places=2,
        help_text="Normalized hazard proximity score [0-1]"
    )
    hazard_count_within_50m = models.IntegerField(default=0)
    avg_hazard_severity_nearby = models.DecimalField(
        max_digits=3, 
        decimal_places=2,
        null=True,
        blank=True
    )
    
    # Road attributes
    road_type = models.CharField(
        max_length=50,
        choices=[
            ('highway', 'Highway'),
            ('local', 'Local Road'),
            ('alley', 'Alley'),
            ('bridge', 'Bridge'),
        ]
    )
    road_width = models.DecimalField(max_digits=4, decimal_places=1, help_text="Meters")
    pavement_condition = models.CharField(
        max_length=20,
        choices=[
            ('good', 'Good'),
            ('fair', 'Fair'),
            ('poor', 'Poor'),
        ]
    )
    has_drainage = models.BooleanField(default=False)
    
    # Environmental features
    elevation_meters = models.IntegerField(help_text="Above sea level")
    slope_degrees = models.DecimalField(max_digits=4, decimal_places=1)
    distance_to_waterway_meters = models.IntegerField()
    tree_density = models.CharField(
        max_length=20,
        choices=[
            ('low', 'Low'),
            ('medium', 'Medium'),
            ('high', 'High'),
        ]
    )
    
    # Historical data
    historical_incidents_count = models.IntegerField(
        default=0,
        help_text="Past incidents on this segment (5 years)"
    )
    flood_history_binary = models.BooleanField(default=False)
    average_rainfall_mm = models.IntegerField(help_text="Seasonal average")
    
    # LABEL (Output - Ground Truth)
    actual_risk_score = models.DecimalField(
        max_digits=3, 
        decimal_places=2,
        help_text="Ground truth risk [0.00 - 1.00]"
    )
    
    # Metadata
    incident_date = models.DateField(null=True, blank=True)
    incident_type = models.CharField(max_length=50, blank=True)
    severity = models.CharField(
        max_length=20,
        choices=[
            ('LOW', 'Low'),
            ('MEDIUM', 'Medium'),
            ('HIGH', 'High'),
        ],
        blank=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'training_data'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['segment_id'], name='idx_training_segment'),
            models.Index(fields=['incident_date'], name='idx_training_date'),
        ]
    
    def __str__(self):
        return f"Training Data for Segment {self.segment_id} - Risk: {self.actual_risk_score}"


class ModelMetadata(models.Model):
    """
    Track ML model versions and performance metrics.
    """
    
    MODEL_TYPES = [
        ('naive_bayes', 'Naive Bayes Validator'),
        ('random_forest', 'Random Forest Risk Predictor'),
        ('consensus', 'Consensus Scorer'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    model_type = models.CharField(max_length=50, choices=MODEL_TYPES)
    model_version = models.CharField(max_length=20)
    
    # Training info
    trained_at = models.DateTimeField()
    training_dataset_size = models.IntegerField(help_text="Number of samples")
    training_duration_seconds = models.IntegerField()
    
    # Performance metrics
    accuracy = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True)
    precision_score = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True)
    recall_score = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True)
    f1_score = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True)
    rmse = models.DecimalField(
        max_digits=4, 
        decimal_places=3, 
        null=True, 
        blank=True,
        help_text="Root Mean Squared Error (for regression)"
    )
    r2_score = models.DecimalField(
        max_digits=4, 
        decimal_places=3, 
        null=True, 
        blank=True,
        help_text="R² score (for regression)"
    )
    
    # Model file reference
    model_file_path = models.CharField(max_length=500, help_text="Path to pickled model")
    
    # Deployment status
    is_active = models.BooleanField(
        default=False, 
        help_text="Currently deployed model"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'model_metadata'
        ordering = ['-trained_at']
        indexes = [
            models.Index(fields=['model_type', 'is_active'], name='idx_model_active'),
        ]
        unique_together = [['model_type', 'model_version']]
    
    def __str__(self):
        status = "ACTIVE" if self.is_active else "INACTIVE"
        return f"{self.get_model_type_display()} v{self.model_version} ({status})"
