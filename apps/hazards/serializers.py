"""
Hazards App - API Serializers

Purpose: Mobile-optimized JSON serialization.

Design Principles:
- Minimal payload size (only essential fields)
- Efficient for low-bandwidth connections
- Support for delta sync (version tracking)
"""

from rest_framework import serializers
from .models import BaselineHazard, CrowdsourcedReport


class BaselineHazardSerializer(serializers.ModelSerializer):
    """
    Serializer for baseline MDRRMO hazards.
    
    Used for:
    - Initial bootstrap sync
    - Delta updates (incremental sync)
    - Nearby hazard searches
    """
    
    class Meta:
        model = BaselineHazard
        fields = [
            'id',
            'hazard_type',
            'latitude',
            'longitude',
            'severity',
            'description',
            'source',
            'verified_by',
            'verified_at',
            'active',
            'version',
        ]
        read_only_fields = ['id', 'version', 'created_at', 'updated_at']


class BaselineHazardMinimalSerializer(serializers.ModelSerializer):
    """
    Ultra-minimal serializer for bandwidth optimization.
    
    Use when only location + type needed (e.g., map markers).
    """
    
    class Meta:
        model = BaselineHazard
        fields = ['id', 'hazard_type', 'latitude', 'longitude', 'severity']


class CrowdsourcedReportSubmitSerializer(serializers.ModelSerializer):
    """
    Serializer for mobile app report submission.
    
    Validation:
    - Coordinates within valid range
    - Required fields present
    - Hazard type valid
    """
    
    class Meta:
        model = CrowdsourcedReport
        fields = [
            'device_id',
            'hazard_type',
            'latitude',
            'longitude',
            'description',
            'reported_at',
            'has_photo',
            'has_video',
            'media_references',
        ]
    
    def validate_latitude(self, value):
        if not (-90 <= value <= 90):
            raise serializers.ValidationError("Latitude must be between -90 and 90")
        return value
    
    def validate_longitude(self, value):
        if not (-180 <= value <= 180):
            raise serializers.ValidationError("Longitude must be between -180 and 180")
        return value


class CrowdsourcedReportDetailSerializer(serializers.ModelSerializer):
    """
    Full report details (for MDRRMO review).
    """
    
    validation_details = serializers.SerializerMethodField()
    
    class Meta:
        model = CrowdsourcedReport
        fields = [
            'id',
            'device_id',
            'hazard_type',
            'latitude',
            'longitude',
            'description',
            'reported_at',
            'received_at',
            'naive_bayes_score',
            'naive_bayes_confidence',
            'consensus_score',
            'consensus_count',
            'review_status',
            'reviewed_by',
            'reviewed_at',
            'review_notes',
            'has_photo',
            'has_video',
            'media_references',
            'validation_details',
        ]
    
    def get_validation_details(self, obj):
        """
        Include validation analysis for MDRRMO review.
        """
        # This would be populated by validation module
        # Placeholder for Prototype 1
        return {
            'naive_bayes_score': obj.naive_bayes_score,
            'confidence': obj.naive_bayes_confidence,
            'consensus_score': obj.consensus_score,
            'supporting_reports': obj.consensus_count,
        }
