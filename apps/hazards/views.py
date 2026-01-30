"""
Hazards App - API Views

Purpose: REST endpoints for hazard data access.

Mobile Integration:
- GET endpoints support delta sync
- POST endpoint queues validation pipeline
- ETag/caching for efficient bandwidth usage
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import BaselineHazard, CrowdsourcedReport
from .serializers import (
    BaselineHazardSerializer,
    BaselineHazardMinimalSerializer,
    CrowdsourcedReportSubmitSerializer,
    CrowdsourcedReportDetailSerializer
)


class BaselineHazardViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoints for baseline MDRRMO hazards.
    
    Endpoints:
    - GET /api/v1/hazards/baseline/ - List all (with pagination)
    - GET /api/v1/hazards/baseline/?since_version=42 - Delta sync
    - GET /api/v1/hazards/baseline/{id}/ - Single hazard detail
    """
    
    queryset = BaselineHazard.objects.filter(active=True)
    serializer_class = BaselineHazardSerializer
    
    def get_queryset(self):
        """
        Filter by version for delta sync.
        """
        queryset = super().get_queryset()
        
        # Delta sync: Only return records updated since version
        since_version = self.request.query_params.get('since_version')
        if since_version:
            queryset = queryset.filter(version__gt=int(since_version))
        
        # Bounding box filter (for regional data)
        bbox = self.request.query_params.get('bbox')
        if bbox:
            # Format: lat1,lng1,lat2,lng2
            try:
                lat1, lng1, lat2, lng2 = map(float, bbox.split(','))
                queryset = queryset.filter(
                    latitude__gte=min(lat1, lat2),
                    latitude__lte=max(lat1, lat2),
                    longitude__gte=min(lng1, lng2),
                    longitude__lte=max(lng1, lng2),
                )
            except (ValueError, TypeError):
                pass  # Invalid bbox, ignore
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        """
        Override to add version metadata in response.
        """
        response = super().list(request, *args, **kwargs)
        
        # Add current version to response
        latest_version = BaselineHazard.objects.order_by('-version').first()
        response.data['current_version'] = latest_version.version if latest_version else 0
        
        return response
    
    @action(detail=False, methods=['get'])
    def nearby(self, request):
        """
        Find hazards near a location.
        
        Query params:
        - latitude: float
        - longitude: float
        - radius: meters (default: 500, max: 5000)
        - types: comma-separated hazard types
        
        Example: /api/v1/hazards/baseline/nearby/?latitude=12.6699&longitude=123.7544&radius=1000
        """
        try:
            lat = float(request.query_params.get('latitude'))
            lng = float(request.query_params.get('longitude'))
        except (TypeError, ValueError):
            return Response(
                {'error': 'Valid latitude and longitude required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        radius = min(int(request.query_params.get('radius', 500)), 5000)  # Cap at 5km
        
        # Simple bounding box search (for Prototype 1)
        # Production: Use PostGIS ST_DWithin for accurate distance
        lat_delta = radius / 111000  # ~111km per degree latitude
        lng_delta = radius / (111000 * abs(lat))  # Adjust for longitude
        
        hazards = BaselineHazard.objects.filter(
            active=True,
            latitude__gte=lat - lat_delta,
            latitude__lte=lat + lat_delta,
            longitude__gte=lng - lng_delta,
            longitude__lte=lng + lng_delta,
        )
        
        # Filter by hazard types if specified
        types = request.query_params.get('types')
        if types:
            type_list = types.split(',')
            hazards = hazards.filter(hazard_type__in=type_list)
        
        serializer = BaselineHazardMinimalSerializer(hazards, many=True)
        
        return Response({
            'search_center': {'latitude': lat, 'longitude': lng},
            'radius_meters': radius,
            'count': hazards.count(),
            'hazards': serializer.data
        })


class CrowdsourcedReportViewSet(viewsets.ModelViewSet):
    """
    API endpoints for crowdsourced hazard reports.
    
    Endpoints:
    - POST /api/v1/hazards/report/ - Submit new report
    - GET /api/v1/hazards/report/ - List reports (admin only)
    """
    
    queryset = CrowdsourcedReport.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CrowdsourcedReportSubmitSerializer
        return CrowdsourcedReportDetailSerializer
    
    def create(self, request, *args, **kwargs):
        """
        Submit new hazard report from mobile app.
        
        Flow:
        1. Validate input
        2. Save report
        3. Trigger Naive Bayes validation (async)
        4. Return report_id + validation status
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Save report
        report = serializer.save()
        
        # TODO: Trigger validation pipeline (Celery task)
        # from apps.validation.tasks import validate_report
        # validate_report.delay(report.id)
        
        # For Prototype 1: Placeholder validation
        report.naive_bayes_score = 0.75  # Placeholder
        report.naive_bayes_confidence = 'HIGH'  # Placeholder
        report.save()
        
        return Response({
            'report_id': report.id,
            'status': 'PENDING_VALIDATION',
            'message': 'Report submitted successfully',
            'validation': {
                'naive_bayes_score': report.naive_bayes_score,
                'confidence': report.naive_bayes_confidence,
                'consensus_score': report.consensus_score,
                'supporting_reports': report.consensus_count - 1,
            },
            'estimated_review_time_hours': 24
        }, status=status.HTTP_201_CREATED)
