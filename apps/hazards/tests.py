"""
Hazards App - Unit Tests

PROTOTYPE 1: Test structure only.
"""

from django.test import TestCase
from .models import BaselineHazard, CrowdsourcedReport


class BaselineHazardModelTest(TestCase):
    """Test BaselineHazard model."""
    
    def test_create_baseline_hazard(self):
        """Test creating a baseline hazard."""
        hazard = BaselineHazard.objects.create(
            latitude=12.6699,
            longitude=123.7544,
            hazard_type='flood_prone',
            severity='HIGH',
            description='Test hazard',
            verified_by='Test Officer',
            verified_at='2026-01-01T00:00:00Z',
            version=1
        )
        self.assertEqual(hazard.hazard_type, 'flood_prone')
        self.assertTrue(hazard.active)


class CrowdsourcedReportModelTest(TestCase):
    """Test CrowdsourcedReport model."""
    
    def test_create_report(self):
        """Test creating a crowdsourced report."""
        report = CrowdsourcedReport.objects.create(
            device_id='test_device_123',
            latitude=12.6699,
            longitude=123.7544,
            hazard_type='cracked_road',
            description='Test report',
            reported_at='2026-01-29T08:00:00Z'
        )
        self.assertEqual(report.review_status, 'PENDING')
        self.assertEqual(report.consensus_count, 1)
