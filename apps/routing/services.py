"""
Routing App - Route Services

Purpose: High-level routing logic and route enrichment.
"""

import logging
from typing import Dict, List
from decimal import Decimal
from apps.hazards.models import BaselineHazard

logger = logging.getLogger(__name__)


class RouteEnricher:
    """
    Enrich calculated routes with hazard information and metadata.
    """
    
    @staticmethod
    def enrich_route(path: List, segments_data: List[Dict]) -> Dict:
        """
        Add hazard warnings and detailed segment info to route.
        
        Args:
            path: List of node IDs
            segments_data: List of segment dictionaries
        
        Returns:
            Enriched route dictionary
        """
        # Find hazards along route
        hazards = RouteEnricher._find_hazards_along_route(segments_data)
        
        # Find nearby evacuation centers
        evacuation_centers = RouteEnricher._find_nearby_evacuation_centers(
            segments_data[-1] if segments_data else None
        )
        
        # Calculate summary statistics
        total_distance = sum(seg['distance'] for seg in segments_data)
        total_risk = sum(seg['risk_score'] for seg in segments_data)
        avg_risk = total_risk / len(segments_data) if segments_data else 0
        
        # Estimate travel time (assume 30 km/h average speed)
        estimated_time_minutes = (total_distance / 1000.0) / 30.0 * 60.0
        
        enriched = {
            'path': path,
            'segments': segments_data,
            'summary': {
                'total_distance_meters': total_distance,
                'total_distance_km': total_distance / 1000.0,
                'total_risk_score': total_risk,
                'average_risk': avg_risk,
                'estimated_time_minutes': estimated_time_minutes,
                'num_segments': len(segments_data)
            },
            'hazards_along_route': hazards,
            'evacuation_centers_nearby': evacuation_centers
        }
        
        return enriched
    
    @staticmethod
    def _find_hazards_along_route(segments_data: List[Dict]) -> List[Dict]:
        """
        Find hazards within 50m of route segments.
        
        Args:
            segments_data: List of segment info
        
        Returns:
            List of hazard dictionaries
        """
        hazards_list = []
        
        for segment in segments_data:
            # Query hazards near segment
            lat = segment.get('start_lat', 0)
            lng = segment.get('start_lng', 0)
            
            lat_delta = 50 / 111000.0  # 50m radius
            lng_delta = 50 / (111000.0 * abs(lat)) if lat != 0 else 0.0005
            
            nearby_hazards = BaselineHazard.objects.filter(
                active=True,
                latitude__gte=Decimal(lat) - Decimal(lat_delta),
                latitude__lte=Decimal(lat) + Decimal(lat_delta),
                longitude__gte=Decimal(lng) - Decimal(lng_delta),
                longitude__lte=Decimal(lng) + Decimal(lng_delta),
            )
            
            for hazard in nearby_hazards:
                hazards_list.append({
                    'hazard_type': hazard.hazard_type,
                    'severity': hazard.severity,
                    'latitude': float(hazard.latitude),
                    'longitude': float(hazard.longitude),
                    'description': hazard.description,
                    'distance_from_route_meters': 25  # Placeholder
                })
        
        return hazards_list
    
    @staticmethod
    def _find_nearby_evacuation_centers(last_segment: Dict) -> List[Dict]:
        """
        Find evacuation centers near route destination.
        
        Args:
            last_segment: Last segment info
        
        Returns:
            List of evacuation center dictionaries
        """
        if not last_segment:
            return []
        
        from apps.routing.models import RoadNode
        
        lat = last_segment.get('end_lat', 0)
        lng = last_segment.get('end_lng', 0)
        
        lat_delta = 200 / 111000.0  # 200m radius
        lng_delta = 200 / (111000.0 * abs(lat)) if lat != 0 else 0.002
        
        centers = RoadNode.objects.filter(
            is_evacuation_center=True,
            latitude__gte=Decimal(lat) - Decimal(lat_delta),
            latitude__lte=Decimal(lat) + Decimal(lat_delta),
            longitude__gte=Decimal(lng) - Decimal(lng_delta),
            longitude__lte=Decimal(lng) + Decimal(lng_delta),
        )
        
        centers_list = []
        for center in centers:
            centers_list.append({
                'name': center.name,
                'latitude': float(center.latitude),
                'longitude': float(center.longitude),
                'capacity': center.capacity,
                'distance_from_end_meters': 100  # Placeholder
            })
        
        return centers_list
