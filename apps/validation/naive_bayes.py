"""
Validation App - Naive Bayes Algorithm

Purpose: Probabilistically validate crowdsourced hazard reports.

Algorithm:
    P(Valid|Features) = [P(Features|Valid) * P(Valid)] / P(Features)

Features:
1. Proximity to baseline MDRRMO hazards
2. Historical hazard frequency at location
3. Hazard type plausibility for area
4. Temporal pattern matching (seasonal, weather)
5. Reporter credibility (if available)

PROTOTYPE 1: Algorithm structure + pseudocode
"""

import logging
from typing import Dict, Tuple
from decimal import Decimal
from apps.hazards.models import BaselineHazard, CrowdsourcedReport

logger = logging.getLogger(__name__)


class NaiveBayesValidator:
    """
    Naive Bayes classifier for hazard report validation.
    
    Usage:
        validator = NaiveBayesValidator()
        score, confidence = validator.validate_report(report)
    """
    
    def __init__(self):
        """
        Initialize validator.
        
        In production:
        - Load trained scikit-learn model from pickle
        - Load feature scaler
        - Load prior probabilities
        """
        self.model = None  # Placeholder for trained model
        self.scaler = None  # Placeholder for feature scaler
        
        # Default priors (would be learned from training data)
        self.prior_valid = 0.7  # 70% of reports are valid
        self.prior_invalid = 0.3  # 30% are spam/false
    
    def validate_report(self, report: CrowdsourcedReport) -> Tuple[float, str, Dict]:
        """
        Validate a single crowdsourced report.
        
        Args:
            report: CrowdsourcedReport instance
        
        Returns:
            (score, confidence, factors)
            - score: float [0.0 - 1.0] probability of validity
            - confidence: str ['LOW', 'MEDIUM', 'HIGH']
            - factors: dict of contributing factor scores
        """
        logger.info(f"Validating report {report.id}")
        
        # Extract features
        features = self._extract_features(report)
        
        # Calculate individual feature probabilities
        factor_scores = self._calculate_factor_scores(features)
        
        # Naive Bayes calculation
        # P(Valid|Features) = [P(Features|Valid) * P(Valid)] / P(Features)
        
        likelihood = self._calculate_likelihood(factor_scores)
        posterior = (likelihood * self.prior_valid) / self._calculate_evidence(likelihood)
        
        # Determine confidence level
        confidence = self._determine_confidence(posterior, factor_scores)
        
        logger.info(f"Report {report.id} validated: score={posterior:.2f}, confidence={confidence}")
        
        return posterior, confidence, factor_scores
    
    def _extract_features(self, report: CrowdsourcedReport) -> Dict:
        """
        Extract features from report for validation.
        
        Returns:
            Dictionary of feature values
        """
        features = {
            'latitude': float(report.latitude),
            'longitude': float(report.longitude),
            'hazard_type': report.hazard_type,
            'reported_at': report.reported_at,
            'device_id': report.device_id,
        }
        
        # Query nearby baseline hazards
        features['nearby_baseline'] = self._find_nearby_baseline_hazards(
            report.latitude, 
            report.longitude
        )
        
        # Query historical reports in area
        features['historical_reports'] = self._query_historical_reports(
            report.latitude, 
            report.longitude, 
            report.hazard_type
        )
        
        return features
    
    def _find_nearby_baseline_hazards(self, lat: Decimal, lng: Decimal, radius_km: float = 1.0) -> list:
        """
        Find MDRRMO baseline hazards near report location.
        
        Args:
            lat: Latitude
            lng: Longitude
            radius_km: Search radius in kilometers
        
        Returns:
            List of nearby BaselineHazard objects
        """
        # Simple bounding box search (Prototype 1)
        # Production: Use PostGIS ST_DWithin
        
        lat_delta = radius_km / 111.0  # ~111km per degree
        lng_delta = radius_km / (111.0 * abs(float(lat)))
        
        nearby = BaselineHazard.objects.filter(
            active=True,
            latitude__gte=lat - Decimal(lat_delta),
            latitude__lte=lat + Decimal(lat_delta),
            longitude__gte=lng - Decimal(lng_delta),
            longitude__lte=lng + Decimal(lng_delta),
        )
        
        return list(nearby)
    
    def _query_historical_reports(self, lat: Decimal, lng: Decimal, hazard_type: str) -> int:
        """
        Count historical approved reports of same hazard type in area.
        
        Args:
            lat: Latitude
            lng: Longitude
            hazard_type: Type of hazard
        
        Returns:
            Count of historical reports
        """
        # Search within 1km radius, last 12 months
        lat_delta = 1.0 / 111.0
        lng_delta = 1.0 / (111.0 * abs(float(lat)))
        
        count = CrowdsourcedReport.objects.filter(
            review_status='APPROVED',
            hazard_type=hazard_type,
            latitude__gte=lat - Decimal(lat_delta),
            latitude__lte=lat + Decimal(lat_delta),
            longitude__gte=lng - Decimal(lng_delta),
            longitude__lte=lng + Decimal(lng_delta),
        ).count()
        
        return count
    
    def _calculate_factor_scores(self, features: Dict) -> Dict[str, float]:
        """
        Calculate individual factor probabilities.
        
        Returns:
            Dictionary of factor scores [0.0 - 1.0]
        """
        factor_scores = {}
        
        # Factor 1: Proximity to baseline hazards
        if features['nearby_baseline']:
            # If there are baseline hazards nearby, higher validity
            min_distance = self._calculate_min_distance(
                features['latitude'],
                features['longitude'],
                features['nearby_baseline']
            )
            # Closer = higher score (inverse exponential decay)
            factor_scores['proximity_to_baseline'] = min(1.0, 1.0 / (1 + min_distance))
        else:
            # No nearby baseline hazards = lower score (but not zero)
            factor_scores['proximity_to_baseline'] = 0.3
        
        # Factor 2: Historical frequency
        historical_count = features['historical_reports']
        # More historical reports = higher validity
        # Logistic function: score = 1 / (1 + e^(-x))
        import math
        factor_scores['historical_frequency'] = 1 / (1 + math.exp(-(historical_count - 2)))
        
        # Factor 3: Hazard type plausibility
        # Would use learned priors from training data
        # For now: simplified lookup
        type_priors = {
            'flood_prone': 0.85,      # Common in Philippines
            'cracked_road': 0.75,
            'impassable_road': 0.70,
            'falling_trees': 0.60,
            'manhole_hazard': 0.50,
            'landslide_risk': 0.65,
            'other': 0.40
        }
        factor_scores['type_plausibility'] = type_priors.get(features['hazard_type'], 0.5)
        
        # Factor 4: Temporal pattern
        # Would check seasonal patterns, weather correlation
        # Placeholder: 0.7 (neutral)
        factor_scores['temporal_pattern'] = 0.7
        
        return factor_scores
    
    def _calculate_min_distance(self, lat: float, lng: float, hazards: list) -> float:
        """
        Calculate minimum distance to nearest baseline hazard (km).
        """
        import math
        
        min_dist = float('inf')
        
        for hazard in hazards:
            # Haversine distance (simplified)
            dlat = math.radians(float(hazard.latitude) - lat)
            dlng = math.radians(float(hazard.longitude) - lng)
            
            a = (math.sin(dlat / 2) ** 2 + 
                 math.cos(math.radians(lat)) * 
                 math.cos(math.radians(float(hazard.latitude))) * 
                 math.sin(dlng / 2) ** 2)
            c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
            distance = 6371 * c  # Earth radius in km
            
            min_dist = min(min_dist, distance)
        
        return min_dist if min_dist != float('inf') else 999.0
    
    def _calculate_likelihood(self, factor_scores: Dict[str, float]) -> float:
        """
        Calculate P(Features|Valid).
        
        Naive Bayes assumption: features are independent.
        P(Features|Valid) = P(F1|Valid) * P(F2|Valid) * ... * P(Fn|Valid)
        """
        # Geometric mean of factor scores
        product = 1.0
        for score in factor_scores.values():
            product *= score
        
        likelihood = product ** (1.0 / len(factor_scores))
        return likelihood
    
    def _calculate_evidence(self, likelihood: float) -> float:
        """
        Calculate P(Features) - normalizing constant.
        
        P(Features) = P(Features|Valid)*P(Valid) + P(Features|Invalid)*P(Invalid)
        """
        # Simplified: assume P(Features|Invalid) = 1 - likelihood
        evidence = (likelihood * self.prior_valid + 
                   (1 - likelihood) * self.prior_invalid)
        return max(evidence, 0.01)  # Prevent division by zero
    
    def _determine_confidence(self, posterior: float, factor_scores: Dict) -> str:
        """
        Determine confidence level based on posterior and factor consistency.
        
        Returns:
            'LOW', 'MEDIUM', or 'HIGH'
        """
        # Check factor score variance (consistency)
        import statistics
        variance = statistics.variance(factor_scores.values())
        
        # High posterior + low variance = HIGH confidence
        if posterior >= 0.8 and variance < 0.05:
            return 'HIGH'
        elif posterior >= 0.6 and variance < 0.1:
            return 'MEDIUM'
        else:
            return 'LOW'


# Factory function
def validate_report(report: CrowdsourcedReport) -> Tuple[float, str, Dict]:
    """
    Convenience function to validate a report.
    
    Usage:
        score, confidence, factors = validate_report(report)
    """
    validator = NaiveBayesValidator()
    return validator.validate_report(report)
