"""
Routing App - Data Models

Purpose: Road network graph for routing algorithms.
"""

from django.db import models
import uuid


class RoadNode(models.Model):
    """
    Intersections/junctions in road network.
    """
    
    NODE_TYPES = [
        ('intersection', 'Intersection'),
        ('dead_end', 'Dead End'),
        ('evacuation_center', 'Evacuation Center'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Location
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    
    # Node type
    node_type = models.CharField(max_length=50, choices=NODE_TYPES)
    name = models.CharField(max_length=200, blank=True)
    
    # Evacuation center info
    is_evacuation_center = models.BooleanField(default=False)
    capacity = models.IntegerField(null=True, blank=True, help_text="People capacity")
    
    class Meta:
        db_table = 'road_nodes'
        indexes = [
            models.Index(fields=['latitude', 'longitude'], name='idx_nodes_geo'),
            models.Index(fields=['is_evacuation_center'], name='idx_evac_center'),
        ]
    
    def __str__(self):
        return f"Node {self.name or self.id} ({self.latitude}, {self.longitude})"


class RoadSegment(models.Model):
    """
    Road segment connecting two nodes (graph edge).
    
    Mobile sync: Incremental updates via version field.
    """
    
    ROAD_TYPES = [
        ('highway', 'Highway'),
        ('local', 'Local Road'),
        ('alley', 'Alley'),
        ('bridge', 'Bridge'),
    ]
    
    PAVEMENT_CONDITIONS = [
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('poor', 'Poor'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Graph connectivity
    start_node = models.ForeignKey(
        RoadNode, 
        on_delete=models.CASCADE, 
        related_name='outgoing_segments'
    )
    end_node = models.ForeignKey(
        RoadNode, 
        on_delete=models.CASCADE, 
        related_name='incoming_segments'
    )
    
    # Geometry
    start_lat = models.DecimalField(max_digits=9, decimal_places=6)
    start_lng = models.DecimalField(max_digits=9, decimal_places=6)
    end_lat = models.DecimalField(max_digits=9, decimal_places=6)
    end_lng = models.DecimalField(max_digits=9, decimal_places=6)
    geometry_line = models.JSONField(
        null=True, 
        blank=True,
        help_text="Full polyline for curved roads (array of [lat, lng])"
    )
    
    # Road attributes
    road_name = models.CharField(max_length=200, blank=True)
    road_type = models.CharField(max_length=50, choices=ROAD_TYPES)
    width_meters = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    pavement_condition = models.CharField(
        max_length=20, 
        choices=PAVEMENT_CONDITIONS,
        default='fair'
    )
    has_drainage = models.BooleanField(default=False)
    bidirectional = models.BooleanField(default=True)
    
    # Risk scoring
    base_risk_score = models.DecimalField(
        max_digits=3, 
        decimal_places=2,
        default=0.0,
        help_text="Static risk from road attributes"
    )
    dynamic_risk_score = models.DecimalField(
        max_digits=3, 
        decimal_places=2,
        default=0.0,
        help_text="Updated with hazard changes (Random Forest output)"
    )
    last_risk_update = models.DateTimeField(null=True, blank=True)
    
    # Distance
    length_meters = models.DecimalField(max_digits=8, decimal_places=2)
    
    # Versioning (for mobile sync)
    version = models.IntegerField(db_index=True, default=1)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'road_segments'
        ordering = ['road_name']
        indexes = [
            models.Index(fields=['start_node', 'end_node'], name='idx_segment_nodes'),
            models.Index(fields=['start_lat', 'start_lng'], name='idx_segment_start_geo'),
            models.Index(fields=['version'], name='idx_segment_version'),
        ]
    
    def __str__(self):
        return f"Segment {self.road_name or self.id} ({self.start_node_id} → {self.end_node_id})"


class RiskWeightedGraph(models.Model):
    """
    Pre-computed graph for routing optimization.
    
    Purpose: Speed up Dijkstra by pre-computing weights.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    graph_version = models.IntegerField(db_index=True, help_text="Graph rebuild version")
    
    segment = models.ForeignKey(
        RoadSegment, 
        on_delete=models.CASCADE,
        related_name='graph_weights'
    )
    
    # Dijkstra weights
    risk_weight = models.DecimalField(
        max_digits=10, 
        decimal_places=4,
        help_text="risk_score^2 * 100 + distance * 0.01"
    )
    distance_weight = models.DecimalField(max_digits=8, decimal_places=2)
    
    # Adjacent segments (for fast traversal)
    adjacent_segments = models.JSONField(
        default=list,
        help_text="Array of connected segment IDs"
    )
    
    computed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'risk_weighted_graph'
        indexes = [
            models.Index(fields=['graph_version'], name='idx_graph_version'),
            models.Index(fields=['segment'], name='idx_graph_segment'),
        ]
    
    def __str__(self):
        return f"Graph v{self.graph_version} - Segment {self.segment_id}"
