"""
Risk Prediction App - Feature Engineering

Purpose: Extract and engineer features for Random Forest training.
"""

import logging
from typing import Dict, List
from decimal import Decimal
from apps.hazards.models import BaselineHazard

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """
    Extract features from road segments for ML model.
    """
    
    @staticmethod
    def extract_features_for_segment(segment) -> Dict:
        """
        Extract all features for a road segment.
        
        Args:
            segment: RoadSegment model instance
        
        Returns:
            Dictionary of feature values
        """
        features = {}
        
        # Hazard proximity features
        hazard_features = FeatureEngineer._extract_hazard_features(segment)
        features.update(hazard_features)
        
        # Road attribute features
        features['road_type'] = segment.road_type
        features['road_width_meters'] = float(segment.width_meters) if segment.width_meters else 6.0
        features['pavement_condition'] = segment.pavement_condition
        features['has_drainage'] = segment.has_drainage
        
        # Environmental features (would come from GIS data)
        # Placeholder for Prototype 1
        features['elevation_meters'] = 10  # Would query elevation API
        features['slope_degrees'] = 2.0
        features['distance_to_waterway_meters'] = 500
        features['tree_density'] = 'medium'
        features['average_rainfall_mm'] = 150
        
        # Historical features
        features['historical_incidents_count'] = 0  # Would query incident database
        features['flood_history_binary'] = False
        features['traffic_volume_category'] = 'medium'
        features['last_maintenance_days_ago'] = 365
        
        return features
    
    @staticmethod
    def _extract_hazard_features(segment) -> Dict:
        """
        Extract hazard-related features for a segment.
        
        Returns:
            Dictionary with hazard proximity features
        """
        # Find hazards within 50m of segment
        lat_delta = 50 / 111000.0
        lng_delta = 50 / (111000.0 * abs(float(segment.start_lat)))
        
        nearby_hazards = BaselineHazard.objects.filter(
            active=True,
            latitude__gte=segment.start_lat - Decimal(lat_delta),
            latitude__lte=segment.start_lat + Decimal(lat_delta),
            longitude__gte=segment.start_lng - Decimal(lng_delta),
            longitude__lte=segment.start_lng + Decimal(lng_delta),
        )
        
        # Count hazards
        hazard_count = nearby_hazards.count()
        
        # Calculate average severity
        severity_map = {'LOW': 0.3, 'MEDIUM': 0.6, 'HIGH': 0.9}
        if hazard_count > 0:
            avg_severity = sum(
                severity_map.get(h.severity, 0.5) 
                for h in nearby_hazards
            ) / hazard_count
        else:
            avg_severity = 0.0
        
        return {
            'hazard_count_within_50m': hazard_count,
            'avg_hazard_severity_nearby': avg_severity
        }
