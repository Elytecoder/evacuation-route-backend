"""
Validation App - Consensus Scoring Algorithm

Purpose: Aggregate multiple crowdsourced reports for same hazard.

Logic:
1. Find spatially clustered reports (within radius)
2. Check temporal proximity (within time window)
3. Weight by reporter diversity
4. Combine Naive Bayes scores
5. Output consensus score + risk classification

PROTOTYPE 1: Algorithm structure + pseudocode
"""

import logging
from typing import List, Tuple, Dict
from decimal import Decimal
from datetime import datetime, timedelta
from apps.hazards.models import CrowdsourcedReport

logger = logging.getLogger(__name__)


class ConsensusScorer:
    """
    Consensus scoring for clustered hazard reports.
    
    Usage:
        scorer = ConsensusScorer()
        consensus_score, risk_level = scorer.calculate_consensus(reports)
    """
    
    def __init__(
        self, 
        spatial_radius_meters: int = 50,
        temporal_window_hours: int = 48
    ):
        """
        Initialize consensus scorer.
        
        Args:
            spatial_radius_meters: Reports within this radius are clustered
            temporal_window_hours: Reports within this time are grouped
        """
        self.spatial_radius_meters = spatial_radius_meters
        self.temporal_window_hours = temporal_window_hours
        
        # Weighting factors
        self.weights = {
            'naive_bayes_score': 0.4,
            'temporal_proximity': 0.2,
            'spatial_clustering': 0.2,
            'reporter_diversity': 0.2
        }
    
    def find_clustered_reports(
        self, 
        target_report: CrowdsourcedReport
    ) -> List[CrowdsourcedReport]:
        """
        Find reports clustered around a target report.
        
        Args:
            target_report: The report to find neighbors for
        
        Returns:
            List of nearby reports (including target)
        """
        # Spatial search
        lat_delta = self.spatial_radius_meters / 111000.0  # ~111km per degree
        lng_delta = self.spatial_radius_meters / (111000.0 * abs(float(target_report.latitude)))
        
        # Temporal window
        time_start = target_report.reported_at - timedelta(hours=self.temporal_window_hours)
        time_end = target_report.reported_at + timedelta(hours=self.temporal_window_hours)
        
        clustered = CrowdsourcedReport.objects.filter(
            hazard_type=target_report.hazard_type,
            latitude__gte=target_report.latitude - Decimal(lat_delta),
            latitude__lte=target_report.latitude + Decimal(lat_delta),
            longitude__gte=target_report.longitude - Decimal(lng_delta),
            longitude__lte=target_report.longitude + Decimal(lng_delta),
            reported_at__gte=time_start,
            reported_at__lte=time_end,
        ).exclude(
            id=target_report.id  # Exclude self
        )
        
        # Include target report in cluster
        all_reports = [target_report] + list(clustered)
        
        logger.info(f"Found {len(all_reports)} reports in cluster around {target_report.id}")
        
        return all_reports
    
    def calculate_consensus(
        self, 
        reports: List[CrowdsourcedReport]
    ) -> Tuple[float, str]:
        """
        Calculate consensus score for clustered reports.
        
        Args:
            reports: List of clustered reports
        
        Returns:
            (consensus_score, risk_classification)
            - consensus_score: float [0.0 - 1.0]
            - risk_classification: str ['LOW', 'MEDIUM', 'HIGH']
        """
        if not reports:
            return 0.0, 'LOW'
        
        # Calculate individual weight components
        naive_bayes_weight = self._calculate_naive_bayes_weight(reports)
        temporal_weight = self._calculate_temporal_weight(reports)
        spatial_weight = self._calculate_spatial_weight(reports)
        diversity_weight = self._calculate_diversity_weight(reports)
        
        # Weighted average
        consensus_score = (
            naive_bayes_weight * self.weights['naive_bayes_score'] +
            temporal_weight * self.weights['temporal_proximity'] +
            spatial_weight * self.weights['spatial_clustering'] +
            diversity_weight * self.weights['reporter_diversity']
        )
        
        # Apply diversity bonus
        consensus_score = min(consensus_score * (1 + diversity_weight * 0.2), 1.0)
        
        # Classify risk level
        risk_level = self._classify_risk(consensus_score)
        
        logger.info(
            f"Consensus score: {consensus_score:.2f}, "
            f"Risk: {risk_level}, "
            f"Reports: {len(reports)}"
        )
        
        return consensus_score, risk_level
    
    def _calculate_naive_bayes_weight(self, reports: List[CrowdsourcedReport]) -> float:
        """
        Average Naive Bayes scores across reports.
        """
        scores = [
            float(r.naive_bayes_score) 
            for r in reports 
            if r.naive_bayes_score is not None
        ]
        
        if not scores:
            return 0.5  # Neutral if no scores
        
        return sum(scores) / len(scores)
    
    def _calculate_temporal_weight(self, reports: List[CrowdsourcedReport]) -> float:
        """
        Weight by temporal clustering (tighter = higher).
        
        More recent reports get higher weight.
        Reports submitted within short time span indicate urgency.
        """
        if len(reports) == 1:
            return 1.0
        
        # Calculate time span
        timestamps = [r.reported_at for r in reports]
        time_span_hours = (max(timestamps) - min(timestamps)).total_seconds() / 3600.0
        
        # Normalize: shorter span = higher weight
        # Linear decay over temporal window
        weight = 1.0 - (time_span_hours / self.temporal_window_hours)
        weight = max(0.0, min(weight, 1.0))
        
        return weight
    
    def _calculate_spatial_weight(self, reports: List[CrowdsourcedReport]) -> float:
        """
        Weight by spatial clustering (tighter = higher).
        
        Calculate centroid and measure dispersion.
        """
        if len(reports) == 1:
            return 1.0
        
        # Calculate centroid
        centroid_lat = sum(float(r.latitude) for r in reports) / len(reports)
        centroid_lng = sum(float(r.longitude) for r in reports) / len(reports)
        
        # Calculate average distance from centroid
        import math
        
        distances = []
        for report in reports:
            dlat = math.radians(float(report.latitude) - centroid_lat)
            dlng = math.radians(float(report.longitude) - centroid_lng)
            
            a = (math.sin(dlat / 2) ** 2 + 
                 math.cos(math.radians(centroid_lat)) * 
                 math.cos(math.radians(float(report.latitude))) * 
                 math.sin(dlng / 2) ** 2)
            c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
            distance_meters = 6371000 * c  # Earth radius in meters
            
            distances.append(distance_meters)
        
        avg_distance = sum(distances) / len(distances)
        
        # Normalize: tighter cluster = higher weight
        weight = 1.0 - (avg_distance / self.spatial_radius_meters)
        weight = max(0.0, min(weight, 1.0))
        
        return weight
    
    def _calculate_diversity_weight(self, reports: List[CrowdsourcedReport]) -> float:
        """
        Weight by reporter diversity.
        
        Different device IDs = higher confidence (not coordinated spam).
        """
        unique_devices = len(set(r.device_id for r in reports))
        
        # Cap at 5 unique reporters for maximum weight
        diversity = min(unique_devices / 5.0, 1.0)
        
        return diversity
    
    def _classify_risk(self, consensus_score: float) -> str:
        """
        Classify risk level based on consensus score.
        
        Thresholds:
        - LOW: < 0.4
        - MEDIUM: 0.4 - 0.7
        - HIGH: >= 0.7
        """
        if consensus_score < 0.4:
            return 'LOW'
        elif consensus_score < 0.7:
            return 'MEDIUM'
        else:
            return 'HIGH'


def calculate_consensus_for_report(
    report: CrowdsourcedReport
) -> Tuple[float, str, int]:
    """
    Convenience function to calculate consensus for a single report.
    
    Args:
        report: Target report
    
    Returns:
        (consensus_score, risk_level, supporting_count)
    """
    scorer = ConsensusScorer()
    
    # Find clustered reports
    clustered = scorer.find_clustered_reports(report)
    
    # Calculate consensus
    consensus_score, risk_level = scorer.calculate_consensus(clustered)
    
    # Supporting reports count (excluding target)
    supporting_count = len(clustered) - 1
    
    return consensus_score, risk_level, supporting_count
