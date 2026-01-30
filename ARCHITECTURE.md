# System Architecture - Mobile-First Evacuation Route Backend

## 🏗️ Architecture Overview

This document details the technical architecture for Prototype 1 of the AI-powered evacuation route recommendation system.

---

## 🎯 Design Philosophy

### Mobile-First Principles
1. **Offline-First Data Strategy**
   - Critical data cached on device
   - Background sync when connectivity available
   - Queue-based report submission

2. **Lightweight API Communication**
   - Minimal JSON payloads
   - Delta/incremental sync (not full downloads)
   - Compressed responses for poor networks

3. **Edge Computation**
   - Route calculation can run on-device (future)
   - Server provides pre-computed risk weights
   - Mobile maintains local road graph

4. **Intermittent Connectivity Handling**
   - Graceful degradation
   - Local-first operations
   - Sync conflict resolution

---

## 📊 Data Flow Architecture

### 1. Baseline Data Initialization (One-Time per Device)

```
Mobile App Install
       ↓
Initial Sync Request → GET /api/sync/bootstrap/
       ↓
Server Returns:
  - Complete baseline_hazards dataset
  - Complete road_segments dataset
  - Complete road_nodes dataset
  - Current version numbers
       ↓
Mobile Caches in Hive/SQLite
       ↓
Ready for Offline Use
```

### 2. Crowdsourced Report Submission

```
User Long-Presses Map
       ↓
Capture: GPS, hazard_type, description, photo
       ↓
[IF ONLINE]
    POST /api/hazards/report/
    Server receives → Naive Bayes validation → Consensus check
    Response: report_id, validation_status
       ↓
[IF OFFLINE]
    Store in local queue (Hive)
    Background sync when online
    Retry with exponential backoff
```

### 3. Validation Pipeline (Server-Side)

```
New Report Received
       ↓
Naive Bayes Module
  - Query nearby baseline hazards
  - Check historical frequency
  - Calculate probability score
  - Assign confidence level
       ↓
Consensus Scoring Module
  - Search for nearby reports (50m radius, 48h window)
  - Aggregate scores
  - Weight by reporter diversity
  - Output: LOW/MEDIUM/HIGH risk
       ↓
MDRRMO Review Queue
  - Add to pending review
  - Attach validation analysis
  - Notify MDRRMO dashboard
```

### 4. Risk Prediction & Routing (Periodic Update)

```
[Scheduled Task - Every 6 Hours]
       ↓
Random Forest Predictor
  - Load approved hazards (since last run)
  - Query affected road segments
  - Extract features (hazard proximity, road attributes)
  - Predict updated risk scores
       ↓
Update road_segments.dynamic_risk_score
Update risk_weighted_graph
Increment version number
       ↓
Mobile Devices Pull Delta Updates
  - GET /api/sync/delta/?roads_version=X
  - Download only changed segments
  - Update local cache
```

### 5. Route Calculation (User-Initiated)

```
User Requests Route (Start → Destination)
       ↓
[OPTION A: Server-Side]
    POST /api/routing/calculate/
      {start_lat, start_lng, end_lat, end_lng}
    Modified Dijkstra runs on server
    Returns: ordered waypoints, risk score, hazards
       ↓
[OPTION B: Client-Side - Future]
    Use locally cached road_segments
    Run Modified Dijkstra on device
    Render route on map
```

### 6. MDRRMO Approval Flow

```
MDRRMO Reviews Pending Reports
       ↓
GET /api/mdrrmo/review-queue/
  Returns: reports + validation scores + spatial context
       ↓
MDRRMO Decision:
  - APPROVE → POST /api/mdrrmo/approve/{id}/
  - REJECT → POST /api/mdrrmo/reject/{id}/
       ↓
[IF APPROVED]
    Insert into baseline_hazards
    Add to training_data
    Increment baseline_version
    Trigger mobile sync notification
```

---

## 🗄️ Database Architecture

### Table Relationships

```
baseline_hazards (1) ────── (M) validation_scores
                                     │
crowdsourced_reports (1) ──────────┘
        │
        └─────────────────── (1) mdrrmo_review
        
road_nodes (1) ──── (M) road_segments (1) ──── (1) risk_weighted_graph
                              │
                              └────── (M) training_data

model_metadata (1) ──── (M) training_data

sync_metadata (1) ──── (M) device_id
```

### Indexing Strategy

**Geospatial Indexes (Critical for Performance):**
```sql
-- PostGIS spatial indexes
CREATE INDEX idx_baseline_hazards_geo 
ON baseline_hazards USING GIST (ST_MakePoint(longitude, latitude));

CREATE INDEX idx_crowdsourced_reports_geo 
ON crowdsourced_reports USING GIST (ST_MakePoint(longitude, latitude));

CREATE INDEX idx_road_segments_geo 
ON road_segments USING GIST (
    ST_MakeLine(
        ST_MakePoint(start_lng, start_lat),
        ST_MakePoint(end_lng, end_lat)
    )
);
```

**Versioning Indexes (For Delta Sync):**
```sql
CREATE INDEX idx_baseline_version ON baseline_hazards (version);
CREATE INDEX idx_roads_version ON road_segments (version);
```

**Query Optimization Indexes:**
```sql
CREATE INDEX idx_review_status ON crowdsourced_reports (review_status);
CREATE INDEX idx_reported_at ON crowdsourced_reports (reported_at DESC);
CREATE INDEX idx_segment_risk ON road_segments (dynamic_risk_score DESC);
```

---

## 🧠 ML Model Architecture

### 1. Naive Bayes Validator

**Type:** Gaussian Naive Bayes Classifier

**Features (Input):**
- `proximity_to_baseline_km`: Distance to nearest MDRRMO hazard
- `historical_frequency`: Past reports in 1km radius (last 12 months)
- `hazard_type_plausibility`: Prior probability for hazard type at location
- `temporal_pattern_match`: Seasonal/weather correlation score
- `reporter_credibility`: User's historical accuracy (if available)

**Labels (Output):**
- `VALID`: High confidence report
- `UNCERTAIN`: Requires additional reports for consensus
- `INVALID`: Likely false positive

**Training Data:**
- Historical MDRRMO-approved reports (positive class)
- Rejected/spam reports (negative class)
- ~1000-5000 samples for initial model

**Model File Structure:**
```
ml_models/naive_bayes/
├── model_v1.0.pkl          # Pickled scikit-learn model
├── scaler_v1.0.pkl         # Feature scaler
├── feature_config.json     # Feature names & types
└── training_metrics.json   # Accuracy, precision, recall
```

---

### 2. Random Forest Risk Predictor

**Type:** Random Forest Regressor

**Features (Input - Per Road Segment):**
```python
[
    'hazard_count_within_50m',      # Count of validated hazards
    'avg_hazard_severity_nearby',   # Mean severity score
    'road_type_encoded',            # One-hot: highway, local, alley
    'road_width_meters',
    'pavement_condition_score',     # 0-10 scale
    'has_drainage',                 # Boolean
    'elevation_meters',
    'slope_degrees',
    'distance_to_waterway_meters',
    'tree_density_score',           # 0-10 scale
    'historical_incidents_count',   # Past 5 years
    'average_rainfall_mm',          # Seasonal data
    'flood_history_binary',         # Has flooded before
    'traffic_volume_category',      # Low/Medium/High
    'last_maintenance_days_ago'
]
```

**Target (Output):**
- `risk_score`: Float [0.0 - 1.0]
  - 0.0 - 0.3: LOW risk
  - 0.3 - 0.6: MEDIUM risk
  - 0.6 - 1.0: HIGH risk

**Hyperparameters:**
```python
RandomForestRegressor(
    n_estimators=100,           # Number of trees
    max_depth=15,               # Prevent overfitting
    min_samples_split=10,
    min_samples_leaf=5,
    random_state=42,
    n_jobs=-1                   # Parallel processing
)
```

**Training Pipeline:**
```
1. Load training_data table
2. Feature engineering (normalize, encode)
3. Train/test split (80/20)
4. Cross-validation (5-fold)
5. Hyperparameter tuning (GridSearchCV)
6. Evaluate: RMSE, MAE, R²
7. Feature importance analysis
8. Save model + metadata
```

**Model File Structure:**
```
ml_models/random_forest/
├── model_v1.0.pkl
├── feature_scaler_v1.0.pkl
├── feature_importances.json
├── training_metrics.json
└── feature_config.json
```

---

### 3. Consensus Scoring (Rule-Based + Weighted Average)

**Not a trainable model** - Uses algorithmic logic:

```python
def calculate_consensus_score(reports, spatial_radius=50, temporal_window=48):
    """
    Args:
        reports: List of crowdsourced_reports within proximity
        spatial_radius: meters
        temporal_window: hours
    
    Returns:
        consensus_score: float [0.0 - 1.0]
    """
    
    weights = {
        'naive_bayes_score': 0.4,
        'temporal_proximity': 0.2,
        'spatial_clustering': 0.2,
        'reporter_diversity': 0.2
    }
    
    # Temporal proximity weight (more recent = higher)
    temporal_weight = [
        1.0 if (now - r.reported_at).hours < 24 else 0.5
        for r in reports
    ]
    
    # Spatial clustering (tighter cluster = higher confidence)
    centroid = calculate_centroid(reports)
    spatial_weight = [
        1.0 - (distance(r, centroid) / spatial_radius)
        for r in reports
    ]
    
    # Reporter diversity (different devices = higher confidence)
    unique_devices = len(set(r.device_id for r in reports))
    diversity_bonus = min(unique_devices / 5, 1.0)  # Cap at 5 reporters
    
    # Weighted average
    consensus = sum([
        r.naive_bayes_score * weights['naive_bayes_score'] * temporal_weight[i] * spatial_weight[i]
        for i, r in enumerate(reports)
    ]) / len(reports)
    
    consensus *= (1 + diversity_bonus * weights['reporter_diversity'])
    
    return min(consensus, 1.0)
```

---

## 🛣️ Modified Dijkstra Algorithm

### Graph Representation

**Node:** Road intersection
```python
class RoadNode:
    id: UUID
    latitude: float
    longitude: float
    is_evacuation_center: bool
```

**Edge:** Road segment
```python
class RoadEdge:
    id: UUID
    start_node: UUID
    end_node: UUID
    risk_score: float         # 0.0 - 1.0
    distance_meters: float
    traversal_time_min: float
    bidirectional: bool
```

### Weight Function (THE KEY MODIFICATION)

Classic Dijkstra minimizes distance. We minimize **RISK**.

```python
def calculate_edge_weight(edge):
    """
    Prioritize safety over distance.
    Risk dominates the weight calculation.
    """
    
    # Exponential penalty for high risk
    risk_penalty = (edge.risk_score ** 2) * 100
    
    # Distance is secondary (small coefficient)
    distance_penalty = edge.distance_meters * 0.01
    
    # Combined weight
    weight = risk_penalty + distance_penalty
    
    return weight

# Example weights:
# Low risk (0.1), 1000m:   weight = 0.01 * 100 + 1000 * 0.01 = 11.0
# High risk (0.8), 500m:   weight = 0.64 * 100 + 500 * 0.01 = 69.0
# → Algorithm prefers longer, safer route
```

### Algorithm Implementation

```python
import heapq
from typing import List, Tuple, Dict

def modified_dijkstra(
    graph: Dict[UUID, List[RoadEdge]],
    start_node: UUID,
    end_node: UUID
) -> Tuple[List[UUID], float, float]:
    """
    Compute safest path from start to end.
    
    Returns:
        path: Ordered list of node IDs
        total_risk: Cumulative risk score
        total_distance: Total distance in meters
    """
    
    # Priority queue: (cumulative_weight, cumulative_risk, cumulative_distance, node, path)
    pq = [(0, 0, 0, start_node, [start_node])]
    visited = set()
    
    # Track best risk score to each node
    best_risk = {start_node: 0}
    
    while pq:
        cum_weight, cum_risk, cum_dist, current, path = heapq.heappop(pq)
        
        # Found destination
        if current == end_node:
            return path, cum_risk, cum_dist
        
        if current in visited:
            continue
        visited.add(current)
        
        # Explore neighbors
        for edge in graph[current]:
            neighbor = edge.end_node
            
            if neighbor in visited:
                continue
            
            # Calculate new cumulative values
            new_risk = cum_risk + edge.risk_score
            new_dist = cum_dist + edge.distance_meters
            new_weight = cum_weight + calculate_edge_weight(edge)
            
            # Only add to queue if this is a better (safer) path
            if neighbor not in best_risk or new_risk < best_risk[neighbor]:
                best_risk[neighbor] = new_risk
                new_path = path + [neighbor]
                heapq.heappush(pq, (new_weight, new_risk, new_dist, neighbor, new_path))
    
    # No path found
    return None, float('inf'), float('inf')
```

### Route Post-Processing

After Dijkstra returns the path, enrich with hazard information:

```python
def enrich_route_with_hazards(path: List[UUID]) -> dict:
    """
    Add hazard warnings along the route.
    """
    
    hazards_along_route = []
    
    for i in range(len(path) - 1):
        segment = get_segment(path[i], path[i+1])
        
        # Find hazards within 50m of segment
        nearby_hazards = query_hazards_near_segment(segment, radius=50)
        
        for hazard in nearby_hazards:
            hazards_along_route.append({
                'type': hazard.hazard_type,
                'severity': hazard.severity,
                'latitude': hazard.latitude,
                'longitude': hazard.longitude,
                'distance_from_route_meters': calculate_distance(segment, hazard)
            })
    
    return {
        'path': path,
        'total_risk_score': sum(get_segment(path[i], path[i+1]).risk_score 
                               for i in range(len(path)-1)),
        'total_distance_km': sum(get_segment(path[i], path[i+1]).distance_meters 
                                for i in range(len(path)-1)) / 1000,
        'estimated_time_minutes': estimate_travel_time(path),
        'hazards_along_route': hazards_along_route,
        'waypoints': [{'lat': node.lat, 'lng': node.lng} for node in path]
    }
```

---

## 🔄 Mobile Sync Protocol

### Delta Sync Algorithm

Mobile devices maintain version numbers:
```json
{
    "device_id": "abc123",
    "baseline_hazards_version": 42,
    "road_segments_version": 18
}
```

Server provides delta updates:

```python
# Endpoint: GET /api/sync/delta/
def get_delta_updates(device_version: int, table: str):
    """
    Return only records updated since device's last sync.
    """
    
    if table == 'baseline_hazards':
        new_records = BaselineHazard.objects.filter(
            version__gt=device_version
        ).values()
        
        return {
            'table': 'baseline_hazards',
            'latest_version': BaselineHazard.objects.latest('version').version,
            'records': list(new_records),
            'count': len(new_records)
        }
```

### Conflict Resolution

If mobile has pending reports while baseline updates:
1. **Server-side wins** for baseline data (authoritative)
2. **Merge strategy** for user reports:
   - Upload queued reports after sync
   - Server validates and deduplicates
   - Returns confirmation + new IDs

---

## 🔐 Data Versioning & Integrity

### Version Increment Triggers

**baseline_hazards version increments when:**
- MDRRMO approves new report
- MDRRMO updates existing hazard
- MDRRMO marks hazard as inactive

**road_segments version increments when:**
- Risk score updated (Random Forest prediction)
- Road attributes modified (MDRRMO)
- New road added / removed

### Checksums (Future Enhancement)

Each sync response includes SHA-256 hash:
```json
{
    "version": 43,
    "checksum": "a3d5f...",
    "records": [...]
}
```

Mobile validates:
- Compute checksum of received data
- Compare with server's checksum
- Retry if mismatch

---

## 📱 Mobile Storage Strategy

### Hive/SQLite Schema (Client-Side)

**Local Tables (Mirror Server):**
```
baseline_hazards_local
road_segments_local
road_nodes_local
crowdsourced_reports_queue  (pending upload)
sync_metadata_local
```

**Storage Estimates:**
- 1000 baseline hazards: ~100 KB
- 5000 road segments: ~500 KB
- Total initial download: ~1-2 MB
- Delta updates: ~10-50 KB per sync

---

## 🚀 Performance Considerations

### Server-Side Optimization
- **Spatial queries**: Use PostGIS indexes
- **ML inference**: Cache predictions for 6 hours
- **API responses**: Redis caching (ETag headers)
- **Background tasks**: Celery for async processing

### Mobile-Side Optimization
- **Lazy loading**: Download road network on-demand (by region)
- **Compression**: GZip API responses
- **Batch sync**: Combine multiple requests
- **Background fetch**: iOS/Android background sync APIs

---

## 📈 Scalability Plan (Future)

### Horizontal Scaling
- Stateless Django apps (load balanced)
- PostgreSQL read replicas
- Redis cluster for caching
- Celery worker pool

### Regional Sharding
- Partition data by municipality
- Mobile downloads only relevant region
- Reduces initial sync size

---

## 🔍 Testing Strategy

### Unit Tests
- Individual algorithm validation
- Model accuracy metrics
- Data validation logic

### Integration Tests
- End-to-end sync workflow
- API contract tests
- Database transaction integrity

### Performance Tests
- Dijkstra on 10,000+ node graph
- Concurrent mobile sync requests
- ML inference latency

---

**Document Version:** 1.0  
**Last Updated:** January 29, 2026  
**Status:** Prototype 1 Architecture Definition
