"""
Routing App - Unit Tests

PROTOTYPE 1: Test structure only.
"""

from django.test import TestCase
from .dijkstra import ModifiedDijkstra


class ModifiedDijkstraTest(TestCase):
    """Test Modified Dijkstra algorithm."""
    
    def test_edge_weight_calculation(self):
        """Test edge weight prioritizes safety over distance."""
        dijkstra = ModifiedDijkstra({})
        
        # Low risk, long distance
        weight1 = dijkstra._calculate_edge_weight(0.1, 1000)
        
        # High risk, short distance
        weight2 = dijkstra._calculate_edge_weight(0.8, 500)
        
        # High risk should have higher weight (less preferred)
        self.assertGreater(weight2, weight1)
