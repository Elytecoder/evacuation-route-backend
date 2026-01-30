"""
Mobile Sync App - API Views

Purpose: Bootstrap and delta sync endpoints for mobile devices.
"""

from rest_framework import views, status
from rest_framework.response import Response
from apps.hazards.models import BaselineHazard
from apps.routing.models import RoadSegment, RoadNode
from apps.hazards.serializers import BaselineHazardSerializer
from .models import SyncMetadata
from django.utils import timezone


class BootstrapSyncView(views.APIView):
    """
    Initial full sync for new app install.
    
    GET /api/v1/sync/bootstrap/
    """
    
    def get(self, request):
        """
        Return complete baseline data for mobile caching.
        """
        device_id = request.headers.get('X-Device-ID')
        
        if not device_id:
            return Response(
                {'error': 'Device ID required in X-Device-ID header'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get all baseline hazards
        hazards = BaselineHazard.objects.filter(active=True)
        hazards_serializer = BaselineHazardSerializer(hazards, many=True)
        
        # Get current versions
        latest_hazard = BaselineHazard.objects.order_by('-version').first()
        latest_segment = RoadSegment.objects.order_by('-version').first()
        
        baseline_version = latest_hazard.version if latest_hazard else 0
        roads_version = latest_segment.version if latest_segment else 0
        
        # For Prototype 1: Return minimal road data
        # Full implementation would include all road segments
        
        response_data = {
            'sync_id': f"sync_{device_id}_{timezone.now().timestamp()}",
            'timestamp': timezone.now().isoformat(),
            'versions': {
                'baseline_hazards': baseline_version,
                'road_segments': roads_version,
                'road_nodes': 1  # Placeholder
            },
            'data': {
                'baseline_hazards': hazards_serializer.data,
                'road_segments': [],  # Would populate in full implementation
                'road_nodes': []  # Would populate in full implementation
            },
            'size_bytes': 0,  # Would calculate actual size
            'checksum': 'abc123'  # Would calculate SHA-256
        }
        
        # Update sync metadata
        SyncMetadata.objects.update_or_create(
            device_id=device_id,
            defaults={
                'baseline_hazards_version': baseline_version,
                'road_segments_version': roads_version,
                'last_sync_at': timezone.now(),
                'sync_status': 'SUCCESS',
                'app_version': request.headers.get('X-App-Version', ''),
                'os_version': request.headers.get('X-OS-Version', '')
            }
        )
        
        return Response(response_data, status=status.HTTP_200_OK)


class DeltaSyncView(views.APIView):
    """
    Incremental sync (only changed data).
    
    GET /api/v1/sync/delta/?baseline_version=42&roads_version=16
    """
    
    def get(self, request):
        """
        Return only data changed since client's last sync.
        """
        device_id = request.headers.get('X-Device-ID')
        
        if not device_id:
            return Response(
                {'error': 'Device ID required in X-Device-ID header'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get client versions
        try:
            baseline_version = int(request.query_params.get('baseline_version', 0))
            roads_version = int(request.query_params.get('roads_version', 0))
        except ValueError:
            return Response(
                {'error': 'Invalid version parameters'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get current versions
        latest_hazard = BaselineHazard.objects.order_by('-version').first()
        latest_segment = RoadSegment.objects.order_by('-version').first()
        
        current_baseline_version = latest_hazard.version if latest_hazard else 0
        current_roads_version = latest_segment.version if latest_segment else 0
        
        # Check if updates available
        has_updates = (
            current_baseline_version > baseline_version or
            current_roads_version > roads_version
        )
        
        if not has_updates:
            return Response({
                'has_updates': False,
                'message': 'Client is up to date'
            }, status=status.HTTP_304_NOT_MODIFIED)
        
        # Get updated baseline hazards
        updated_hazards = BaselineHazard.objects.filter(
            version__gt=baseline_version
        )
        hazards_serializer = BaselineHazardSerializer(updated_hazards, many=True)
        
        # Get updated road segments
        updated_segments = RoadSegment.objects.filter(
            version__gt=roads_version
        )
        
        response_data = {
            'sync_id': f"sync_{device_id}_{timezone.now().timestamp()}",
            'timestamp': timezone.now().isoformat(),
            'has_updates': True,
            'versions': {
                'baseline_hazards': {
                    'current': current_baseline_version,
                    'client': baseline_version,
                    'updates_count': updated_hazards.count()
                },
                'road_segments': {
                    'current': current_roads_version,
                    'client': roads_version,
                    'updates_count': updated_segments.count()
                }
            },
            'data': {
                'baseline_hazards': hazards_serializer.data,
                'road_segments': []  # Would serialize updated segments
            },
            'size_bytes': 0,
            'checksum': 'def456'
        }
        
        # Update sync metadata
        SyncMetadata.objects.update_or_create(
            device_id=device_id,
            defaults={
                'baseline_hazards_version': current_baseline_version,
                'road_segments_version': current_roads_version,
                'last_sync_at': timezone.now(),
                'sync_status': 'SUCCESS'
            }
        )
        
        return Response(response_data, status=status.HTTP_200_OK)


class SyncStatusView(views.APIView):
    """
    Report device sync status.
    
    POST /api/v1/sync/status/
    """
    
    def post(self, request):
        """
        Record device sync status for monitoring.
        """
        device_id = request.data.get('device_id')
        
        if not device_id:
            return Response(
                {'error': 'device_id required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update sync metadata
        SyncMetadata.objects.update_or_create(
            device_id=device_id,
            defaults={
                'baseline_hazards_version': request.data.get('baseline_hazards_version', 0),
                'road_segments_version': request.data.get('road_segments_version', 0),
                'last_sync_at': request.data.get('last_sync_at', timezone.now()),
                'sync_status': request.data.get('sync_status', 'SUCCESS'),
                'app_version': request.data.get('app_version', ''),
                'os_version': request.data.get('os_version', '')
            }
        )
        
        return Response({
            'message': 'Sync status recorded',
            'device_id': device_id
        }, status=status.HTTP_200_OK)
