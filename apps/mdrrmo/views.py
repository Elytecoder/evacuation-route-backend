"""
MDRRMO App - API Views

Purpose: Review queue and approval workflow for MDRRMO officials.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.hazards.models import CrowdsourcedReport, BaselineHazard
from apps.hazards.serializers import CrowdsourcedReportDetailSerializer
from django.utils import timezone


class MDRRMOReviewViewSet(viewsets.ReadOnlyModelViewSet):
    """
    MDRRMO review queue endpoints.
    
    GET /api/v1/mdrrmo/review-queue/ - List pending reports
    POST /api/v1/mdrrmo/approve/{id}/ - Approve report
    POST /api/v1/mdrrmo/reject/{id}/ - Reject report
    """
    
    queryset = CrowdsourcedReport.objects.all()
    serializer_class = CrowdsourcedReportDetailSerializer
    
    def get_queryset(self):
        """
        Filter by review status.
        """
        queryset = super().get_queryset()
        
        # Filter by status
        review_status = self.request.query_params.get('status')
        if review_status:
            queryset = queryset.filter(review_status=review_status)
        else:
            # Default: only pending
            queryset = queryset.filter(review_status='PENDING')
        
        # Order by validation score (highest first)
        queryset = queryset.order_by('-naive_bayes_score', '-received_at')
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """
        Approve a crowdsourced report.
        
        Actions:
        1. Update report status
        2. Create baseline hazard
        3. Add to training data
        4. Increment baseline version
        """
        report = self.get_object()
        
        if report.review_status != 'PENDING':
            return Response(
                {'error': 'Report already reviewed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Extract review data
        reviewer_name = request.data.get('reviewer_name', 'MDRRMO Officer')
        notes = request.data.get('notes', '')
        severity = request.data.get('severity', 'MEDIUM')
        add_to_baseline = request.data.get('add_to_baseline', True)
        
        # Update report status
        report.review_status = 'APPROVED'
        report.reviewed_by = reviewer_name
        report.reviewed_at = timezone.now()
        report.review_notes = notes
        report.save()
        
        baseline_hazard = None
        
        # Add to baseline hazards
        if add_to_baseline:
            # Get latest version
            latest = BaselineHazard.objects.order_by('-version').first()
            new_version = (latest.version + 1) if latest else 1
            
            baseline_hazard = BaselineHazard.objects.create(
                latitude=report.latitude,
                longitude=report.longitude,
                hazard_type=report.hazard_type,
                severity=severity,
                description=report.description,
                source='CROWDSOURCED_APPROVED',
                verified_by=reviewer_name,
                verified_at=timezone.now(),
                active=True,
                version=new_version
            )
            
            # TODO: Add to training data
            # TODO: Trigger mobile sync notification
        
        return Response({
            'report_id': str(report.id),
            'status': 'APPROVED',
            'baseline_hazard_id': str(baseline_hazard.id) if baseline_hazard else None,
            'baseline_version': baseline_hazard.version if baseline_hazard else None,
            'message': 'Report approved and added to baseline data',
            'actions_taken': [
                'Updated report status',
                'Added to baseline_hazards' if add_to_baseline else 'Not added to baseline',
                'Incremented baseline version' if add_to_baseline else ''
            ],
            'reviewed_at': report.reviewed_at.isoformat()
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """
        Reject a crowdsourced report.
        """
        report = self.get_object()
        
        if report.review_status != 'PENDING':
            return Response(
                {'error': 'Report already reviewed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Extract review data
        reviewer_name = request.data.get('reviewer_name', 'MDRRMO Officer')
        reason = request.data.get('reason', 'OTHER')
        notes = request.data.get('notes', '')
        
        # Update report status
        report.review_status = 'REJECTED'
        report.reviewed_by = reviewer_name
        report.reviewed_at = timezone.now()
        report.review_notes = f"Reason: {reason}. {notes}"
        report.save()
        
        return Response({
            'report_id': str(report.id),
            'status': 'REJECTED',
            'message': 'Report rejected',
            'reviewed_at': report.reviewed_at.isoformat()
        }, status=status.HTTP_200_OK)
