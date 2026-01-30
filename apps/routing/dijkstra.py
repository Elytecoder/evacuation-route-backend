"""
Routing App - Modified Dijkstra Algorithm

Purpose: Compute SAFEST route (not shortest).

Key Modifications:
1. Edge weight = RISK (not distance)
2. Distance is secondary tiebreaker
3. Exponential penalty for high risk
4. Prefer longer, safer routes

PROTOTYPE 1: Complete algorithm implementation
"""

import heapq
import logging
from typing import List, Dict, Tuple, Optional
from decimal import Decimal
import uuid

logger = logging.getLogger(__name__)


class ModifiedDijkstra:
    """
    Modified Dijkstra algorithm for safest path routing.
    
    Usage:
        dijkstra = ModifiedDijkstra(graph)
        path, risk, distance = dijkstra.find_safest_path(start_node, end_node)
    """
    
    def __init__(self, graph: Dict[uuid.UUID, List[Dict]]):
        """
        Initialize with road network graph.
        
        Args:
            graph: Dictionary mapping node_id to list of adjacent edges
                   Format: {
                       node_id: [
                           {
                               'end_node': uuid,
                               'segment_id': uuid,
                               'risk_score': float,
                               'distance': float,
                               'road_name': str
                           }
                       ]
                   }
        """
        self.graph = graph
        self.max_iterations = 10000  # Prevent infinite loops
    
    def find_safest_path(
        self, 
        start_node: uuid.UUID, 
        end_node: uuid.UUID,
        max_risk_threshold: float = 1.0
    ) -> Tuple[Optional[List[uuid.UUID]], float, float]:
        """
        Compute safest path from start to end.
        
        Args:
            start_node: Starting node UUID
            end_node: Destination node UUID
            max_risk_threshold: Maximum acceptable cumulative risk (0.0-1.0)
        
        Returns:
            (path, total_risk, total_distance)
            - path: Ordered list of node IDs (None if no path found)
            - total_risk: Cumulative risk score
            - total_distance: Total distance in meters
        """
        logger.info(f"Computing safest path: {start_node} → {end_node}")
        
        # Validate start and end nodes exist in graph
        if start_node not in self.graph or end_node not in self.graph:
            logger.error("Start or end node not in graph")
            return None, float('inf'), float('inf')
        
        # Priority queue: (cumulative_weight, cumulative_risk, cumulative_distance, node, path)
        pq = [(0, 0, 0, start_node, [start_node])]
        
        # Track visited nodes
        visited = set()
        
        # Track best risk to each node (for pruning)
        best_risk = {start_node: 0}
        
        iterations = 0
        
        while pq and iterations < self.max_iterations:
            iterations += 1
            
            # Pop node with lowest weight
            cum_weight, cum_risk, cum_dist, current, path = heapq.heappop(pq)
            
            # Found destination
            if current == end_node:
                logger.info(
                    f"Path found: {len(path)} nodes, "
                    f"Risk: {cum_risk:.3f}, "
                    f"Distance: {cum_dist:.1f}m, "
                    f"Iterations: {iterations}"
                )
                return path, cum_risk, cum_dist
            
            # Skip if already visited
            if current in visited:
                continue
            
            visited.add(current)
            
            # Explore neighbors
            neighbors = self.graph.get(current, [])
            
            for edge in neighbors:
                neighbor = edge['end_node']
                
                if neighbor in visited:
                    continue
                
                # Calculate new cumulative values
                new_risk = cum_risk + edge['risk_score']
                new_dist = cum_dist + edge['distance']
                
                # Apply risk threshold (prune dangerous paths)
                if new_risk > max_risk_threshold:
                    continue
                
                # Calculate weight (THE KEY MODIFICATION)
                edge_weight = self._calculate_edge_weight(
                    edge['risk_score'], 
                    edge['distance']
                )
                new_weight = cum_weight + edge_weight
                
                # Only add to queue if this is a better (safer) path
                if neighbor not in best_risk or new_risk < best_risk[neighbor]:
                    best_risk[neighbor] = new_risk
                    new_path = path + [neighbor]
                    heapq.heappush(
                        pq, 
                        (new_weight, new_risk, new_dist, neighbor, new_path)
                    )
        
        # No path found
        logger.warning(f"No path found after {iterations} iterations")
        return None, float('inf'), float('inf')
    
    def _calculate_edge_weight(self, risk_score: float, distance_meters: float) -> float:
        """
        Calculate edge weight for Dijkstra.
        
        KEY MODIFICATION: Risk dominates the weight.
        
        Formula:
            weight = (risk_score^2 * 100) + (distance_meters * 0.01)
        
        Examples:
            Low risk (0.1), 1000m:   weight = 0.01 * 100 + 1000 * 0.01 = 11.0
            High risk (0.8), 500m:   weight = 0.64 * 100 + 500 * 0.01 = 69.0
            → Algorithm prefers longer, safer route
        
        Args:
            risk_score: Risk score [0.0 - 1.0]
            distance_meters: Distance in meters
        
        Returns:
            weight: Combined weight value
        """
        # Exponential penalty for risk
        risk_penalty = (risk_score ** 2) * 100
        
        # Distance is secondary (small coefficient)
        distance_penalty = distance_meters * 0.01
        
        # Combined weight
        weight = risk_penalty + distance_penalty
        
        return weight
    
    def find_k_safest_paths(
        self, 
        start_node: uuid.UUID, 
        end_node: uuid.UUID,
        k: int = 3
    ) -> List[Tuple[List[uuid.UUID], float, float]]:
        """
        Find k alternative safest paths (Yen's algorithm adaptation).
        
        Args:
            start_node: Starting node
            end_node: Destination node
            k: Number of alternative paths to find
        
        Returns:
            List of (path, risk, distance) tuples
        """
        # For Prototype 1: Return only single path
        # Full k-paths implementation would use Yen's algorithm
        
        path, risk, distance = self.find_safest_path(start_node, end_node)
        
        if path is None:
            return []
        
        return [(path, risk, distance)]


class GraphBuilder:
    """
    Build graph representation from RoadSegment models.
    """
    
    @staticmethod
    def build_graph_from_segments(segments) -> Dict:
        """
        Build adjacency list graph from road segments.
        
        Args:
            segments: QuerySet of RoadSegment objects
        
        Returns:
            Dictionary graph representation
        """
        graph = {}
        
        for segment in segments:
            start_id = segment.start_node_id
            end_id = segment.end_node_id
            
            # Use dynamic risk score (updated by Random Forest)
            risk_score = float(segment.dynamic_risk_score)
            distance = float(segment.length_meters)
            
            # Add forward edge
            if start_id not in graph:
                graph[start_id] = []
            
            graph[start_id].append({
                'end_node': end_id,
                'segment_id': segment.id,
                'risk_score': risk_score,
                'distance': distance,
                'road_name': segment.road_name or ''
            })
            
            # Add reverse edge if bidirectional
            if segment.bidirectional:
                if end_id not in graph:
                    graph[end_id] = []
                
                graph[end_id].append({
                    'end_node': start_id,
                    'segment_id': segment.id,
                    'risk_score': risk_score,
                    'distance': distance,
                    'road_name': segment.road_name or ''
                })
        
        logger.info(f"Built graph with {len(graph)} nodes")
        
        return graph
    
    @staticmethod
    def find_nearest_node(latitude: float, longitude: float):
        """
        Find nearest road node to given coordinates.
        
        Args:
            latitude: Target latitude
            longitude: Target longitude
        
        Returns:
            Nearest RoadNode instance
        """
        from apps.routing.models import RoadNode
        import math
        
        # Simple nearest neighbor search (Prototype 1)
        # Production: Use spatial database index
        
        nodes = RoadNode.objects.all()
        
        min_distance = float('inf')
        nearest_node = None
        
        for node in nodes:
            # Haversine distance
            dlat = math.radians(float(node.latitude) - latitude)
            dlng = math.radians(float(node.longitude) - longitude)
            
            a = (math.sin(dlat / 2) ** 2 + 
                 math.cos(math.radians(latitude)) * 
                 math.cos(math.radians(float(node.latitude))) * 
                 math.sin(dlng / 2) ** 2)
            c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
            distance = 6371000 * c  # meters
            
            if distance < min_distance:
                min_distance = distance
                nearest_node = node
        
        return nearest_node


def calculate_route(
    start_lat: float, 
    start_lng: float, 
    end_lat: float, 
    end_lng: float
) -> Dict:
    """
    Convenience function to calculate safest route.
    
    Usage:
        route = calculate_route(12.6700, 123.7545, 12.6850, 123.7620)
    
    Returns:
        Dictionary with route details
    """
    from apps.routing.models import RoadSegment
    
    # Find nearest nodes to start/end coordinates
    start_node = GraphBuilder.find_nearest_node(start_lat, start_lng)
    end_node = GraphBuilder.find_nearest_node(end_lat, end_lng)
    
    if not start_node or not end_node:
        return {
            'status': 'ERROR',
            'message': 'Could not find nearby road nodes'
        }
    
    # Build graph
    segments = RoadSegment.objects.all()
    graph = GraphBuilder.build_graph_from_segments(segments)
    
    # Run Dijkstra
    dijkstra = ModifiedDijkstra(graph)
    path, total_risk, total_distance = dijkstra.find_safest_path(
        start_node.id, 
        end_node.id
    )
    
    if path is None:
        return {
            'status': 'NO_ROUTE_FOUND',
            'message': 'No safe route available'
        }
    
    return {
        'status': 'SUCCESS',
        'path': path,
        'total_risk': total_risk,
        'total_distance': total_distance,
        'num_segments': len(path) - 1
    }
