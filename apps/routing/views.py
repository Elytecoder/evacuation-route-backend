"""
Routing App - API Views

Purpose: REST endpoints for route calculation.
"""

from rest_framework import views, status
from rest_framework.response import Response
from .dijkstra import calculate_route
from .services import RouteEnricher


class RouteCalculationView(views.APIView):
    """
    Calculate safest evacuation route.
    
    POST /api/v1/routing/calculate/
    """
    
    def post(self, request):
        """
        Calculate route from start to end coordinates.
        
        Request body:
        {
            "start_latitude": 12.6700,
            "start_longitude": 123.7545,
            "end_latitude": 12.6850,
            "end_longitude": 123.7620,
            "prefer_evacuation_centers": true,
            "max_risk_threshold": 0.6
        }
        """
        # Extract parameters
        start_lat = request.data.get('start_latitude')
        start_lng = request.data.get('start_longitude')
        end_lat = request.data.get('end_latitude')
        end_lng = request.data.get('end_longitude')
        
        # Validate parameters
        if not all([start_lat, start_lng, end_lat, end_lng]):
            return Response(
                {'error': 'Missing required coordinates'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Calculate route
        route_result = calculate_route(
            float(start_lat),
            float(start_lng),
            float(end_lat),
            float(end_lng)
        )
        
        if route_result['status'] != 'SUCCESS':
            return Response(
                {
                    'error': route_result['status'],
                    'message': route_result.get('message', 'Route calculation failed')
                },
                status=status.HTTP_404_NOT_FOUND if route_result['status'] == 'NO_ROUTE_FOUND' 
                       else status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Enrich route with hazard info
        # enriched_route = RouteEnricher.enrich_route(
        #     route_result['path'],
        #     []  # Would populate with actual segment data
        # )
        
        # For Prototype 1: Return simplified response
        return Response({
            'status': 'SUCCESS',
            'route': {
                'path': [str(node_id) for node_id in route_result['path']],
                'summary': {
                    'total_distance_meters': route_result['total_distance'],
                    'total_distance_km': route_result['total_distance'] / 1000.0,
                    'total_risk_score': route_result['total_risk'],
                    'num_segments': route_result['num_segments']
                }
            }
        }, status=status.HTTP_200_OK)


class GraphVersionView(views.APIView):
    """
    Get current road network graph version.
    
    GET /api/v1/routing/graph-version/
    """
    
    def get(self, request):
        """
        Return current graph version for mobile cache validation.
        """
        from apps.routing.models import RoadSegment, RoadNode
        
        # Get latest version
        latest_segment = RoadSegment.objects.order_by('-version').first()
        version = latest_segment.version if latest_segment else 0
        
        return Response({
            'graph_version': version,
            'road_segments_version': version,
            'total_nodes': RoadNode.objects.count(),
            'total_segments': RoadSegment.objects.count()
        })
