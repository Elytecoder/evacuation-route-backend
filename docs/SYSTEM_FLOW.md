# System Flow Visualization

## 🎯 Complete System Flow (Baseline → Route Recommendation)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    STEP 1: BASELINE DATA (MDRRMO)                        │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  MDRRMO Bulan Provides Trusted Hazard Data:                    │    │
│  │  • Cracked roads                                                │    │
│  │  • Impassable roads                                             │    │
│  │  • High risk of falling trees                                   │    │
│  │  • Manholes                                                     │    │
│  │  • Flood-prone areas                                            │    │
│  │  • Other identified hazards                                     │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                 │                                        │
│                                 ▼                                        │
│         ┌──────────────────────────────────────────┐                    │
│         │   baseline_hazards Table (Database)      │                    │
│         │   - Pre-validated                         │                    │
│         │   - Version-tracked                       │                    │
│         │   - Cached on mobile                      │                    │
│         └──────────────────────────────────────────┘                    │
└─────────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│               STEP 2: CROWDSOURCED HAZARD REPORTS                        │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  Mobile User Actions:                                           │    │
│  │  1. Long-press on map to tag location                           │    │
│  │  2. Select hazard type (dropdown)                               │    │
│  │  3. Write description                                            │    │
│  │  4. Optionally attach photo/video                               │    │
│  │  5. Submit report                                                │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                 │                                        │
│                                 ▼                                        │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │  IF ONLINE:                    IF OFFLINE:                       │   │
│  │  • POST to /api/hazards/report/ • Store in local queue (Hive)   │   │
│  │  • Receive validation response  • Show "queued" message          │   │
│  │                                • Sync when connectivity returns  │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                 │                                        │
│                                 ▼                                        │
│         ┌──────────────────────────────────────────┐                    │
│         │  crowdsourced_reports Table               │                    │
│         │  - Status: PENDING                         │                    │
│         │  - Awaiting validation                     │                    │
│         └──────────────────────────────────────────┘                    │
└─────────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│           STEP 3: NAIVE BAYES VALIDATION + CONSENSUS SCORING             │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  Naive Bayes Validator (apps/validation/naive_bayes.py)        │    │
│  │                                                                  │    │
│  │  Calculates: P(Valid|Features)                                  │    │
│  │                                                                  │    │
│  │  Features Analyzed:                                              │    │
│  │  ✓ Proximity to baseline MDRRMO hazards                         │    │
│  │  ✓ Historical hazard frequency in area                          │    │
│  │  ✓ Hazard type plausibility                                     │    │
│  │  ✓ Temporal pattern matching (seasonal, weather)                │    │
│  │  ✓ Reporter credibility (if available)                          │    │
│  │                                                                  │    │
│  │  Output:                                                         │    │
│  │  • Probability score [0.0 - 1.0]                                │    │
│  │  • Confidence level [LOW/MEDIUM/HIGH]                           │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                 │                                        │
│                                 ▼                                        │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  Consensus Scorer (apps/validation/consensus.py)                │    │
│  │                                                                  │    │
│  │  IF multiple reports within 50m radius & 48 hour window:        │    │
│  │                                                                  │    │
│  │  Weighs:                                                         │    │
│  │  • Naive Bayes scores (40%)                                     │    │
│  │  • Temporal proximity (20%)                                     │    │
│  │  • Spatial clustering (20%)                                     │    │
│  │  • Reporter diversity (20%)                                     │    │
│  │                                                                  │    │
│  │  Output:                                                         │    │
│  │  • Consensus score [0.0 - 1.0]                                  │    │
│  │  • Risk classification [LOW/MEDIUM/HIGH]                        │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                 │                                        │
│                                 ▼                                        │
│         ┌──────────────────────────────────────────┐                    │
│         │  validation_scores Table                  │                    │
│         │  - Naive Bayes score                       │                    │
│         │  - Confidence level                        │                    │
│         │  - Consensus score                         │                    │
│         │  - Contributing factors                    │                    │
│         └──────────────────────────────────────────┘                    │
└─────────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    STEP 4: VALIDATED HAZARD SCORES                       │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  Report Status Updated:                                         │    │
│  │  • naive_bayes_score: 0.78                                      │    │
│  │  • naive_bayes_confidence: HIGH                                 │    │
│  │  • consensus_score: 0.82                                        │    │
│  │  • review_status: PENDING (awaiting MDRRMO)                     │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                 │                                        │
│                                 ▼                                        │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  MDRRMO Review Queue (apps/mdrrmo/views.py)                     │    │
│  │                                                                  │    │
│  │  MDRRMO Officer Sees:                                            │    │
│  │  • Original report details                                       │    │
│  │  • Validation scores                                             │    │
│  │  • Spatial context (nearby hazards)                             │    │
│  │  • Supporting reports count                                      │    │
│  │                                                                  │    │
│  │  Actions:                                                        │    │
│  │  ✓ APPROVE → Add to baseline_hazards                            │    │
│  │  ✗ REJECT → Mark as invalid                                     │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                 │                                        │
│                      ┌──────────┴──────────┐                            │
│                      ▼                      ▼                            │
│           ┌──────────────────┐  ┌──────────────────┐                   │
│           │  IF APPROVED      │  │  IF REJECTED      │                   │
│           │  • Add to         │  │  • Mark status    │                   │
│           │    baseline       │  │  • No baseline    │                   │
│           │  • Increment      │  │    addition       │                   │
│           │    version        │  │                   │                   │
│           │  • Add to         │  │                   │                   │
│           │    training data  │  │                   │                   │
│           │  • Trigger mobile │  │                   │                   │
│           │    sync           │  │                   │                   │
│           └──────────────────┘  └──────────────────┘                   │
└─────────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│          STEP 5: RANDOM FOREST ROAD RISK PREDICTION                      │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  Random Forest Predictor (apps/risk_prediction/predictor.py)   │    │
│  │                                                                  │    │
│  │  Scheduled Task (Every 6 hours):                                │    │
│  │  1. Load approved hazards since last run                        │    │
│  │  2. For each affected road segment:                             │    │
│  │     - Extract 15+ features:                                     │    │
│  │       • Hazard count within 50m                                 │    │
│  │       • Average hazard severity                                 │    │
│  │       • Road type (highway/local/alley)                         │    │
│  │       • Road width                                              │    │
│  │       • Pavement condition                                      │    │
│  │       • Has drainage                                            │    │
│  │       • Elevation                                               │    │
│  │       • Slope                                                   │    │
│  │       • Distance to waterway                                    │    │
│  │       • Tree density                                            │    │
│  │       • Historical incidents                                    │    │
│  │       • Flood history                                           │    │
│  │       • Rainfall patterns                                       │    │
│  │     - Predict risk score [0.0 - 1.0]                           │    │
│  │  3. Update road_segments.dynamic_risk_score                     │    │
│  │  4. Increment road_segments.version                             │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                 │                                        │
│                                 ▼                                        │
│         ┌──────────────────────────────────────────┐                    │
│         │  road_segments Table Updated              │                    │
│         │  - dynamic_risk_score: NEW VALUES         │                    │
│         │  - version: INCREMENTED                    │                    │
│         │  - last_risk_update: TIMESTAMP             │                    │
│         └──────────────────────────────────────────┘                    │
└─────────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                STEP 6: RISK-WEIGHTED ROAD NETWORK                        │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  Graph Structure (apps/routing/models.py)                       │    │
│  │                                                                  │    │
│  │  Nodes (road_nodes):                                            │    │
│  │  • Intersections                                                │    │
│  │  • Dead ends                                                    │    │
│  │  • Evacuation centers (flagged)                                 │    │
│  │                                                                  │    │
│  │  Edges (road_segments):                                         │    │
│  │  • Start node → End node                                        │    │
│  │  • Risk score (from Random Forest)                              │    │
│  │  • Distance (meters)                                            │    │
│  │  • Road name                                                    │    │
│  │  • Bidirectional flag                                           │    │
│  │                                                                  │    │
│  │  Pre-computed (risk_weighted_graph):                            │    │
│  │  • Edge weight = (risk² × 100) + (distance × 0.01)             │    │
│  │  • Adjacent segments (for fast traversal)                       │    │
│  └────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│          STEP 7: MODIFIED DIJKSTRA ALGORITHM (SAFEST PATH)               │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  User Action:                                                   │    │
│  │  1. Opens mobile app                                            │    │
│  │  2. Selects start location (current GPS)                        │    │
│  │  3. Selects destination (tap on map or search)                  │    │
│  │  4. Taps "Calculate Safest Route"                               │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                 │                                        │
│                                 ▼                                        │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  API Call:                                                      │    │
│  │  POST /api/v1/routing/calculate/                                │    │
│  │  {                                                               │    │
│  │    "start_latitude": 12.6700,                                   │    │
│  │    "start_longitude": 123.7545,                                 │    │
│  │    "end_latitude": 12.6850,                                     │    │
│  │    "end_longitude": 123.7620,                                   │    │
│  │    "prefer_evacuation_centers": true,                           │    │
│  │    "max_risk_threshold": 0.6                                    │    │
│  │  }                                                               │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                 │                                        │
│                                 ▼                                        │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  Modified Dijkstra (apps/routing/dijkstra.py)                   │    │
│  │                                                                  │    │
│  │  Algorithm:                                                      │    │
│  │  1. Find nearest node to start coordinates                      │    │
│  │  2. Find nearest node to end coordinates                        │    │
│  │  3. Build graph from road_segments                              │    │
│  │  4. Priority queue: (cum_weight, cum_risk, cum_dist, node, path)│    │
│  │  5. For each edge:                                              │    │
│  │     weight = (risk_score^2 × 100) + (distance × 0.01)          │    │
│  │                                                                  │    │
│  │  KEY MODIFICATION:                                               │    │
│  │  • Risk dominates weight (exponential penalty)                  │    │
│  │  • Distance is secondary (small coefficient)                    │    │
│  │  • Algorithm prefers longer, safer routes                       │    │
│  │                                                                  │    │
│  │  Example weights:                                                │    │
│  │  • Low risk (0.1), 1000m:  weight = 1 + 10 = 11                │    │
│  │  • High risk (0.8), 500m:  weight = 64 + 5 = 69                │    │
│  │    → Longer safe route preferred!                               │    │
│  │                                                                  │    │
│  │  6. Return safest path (ordered list of nodes)                  │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                 │                                        │
│                                 ▼                                        │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  Route Enrichment (apps/routing/services.py)                    │    │
│  │                                                                  │    │
│  │  Add to route:                                                   │    │
│  │  • Hazards along route (within 50m)                             │    │
│  │  • Evacuation centers near destination (within 200m)            │    │
│  │  • Summary statistics:                                           │    │
│  │    - Total distance (km)                                        │    │
│  │    - Total risk score                                           │    │
│  │    - Average risk                                               │    │
│  │    - Estimated travel time                                      │    │
│  │    - Number of segments                                         │    │
│  └────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│              STEP 8: EVACUATION ROUTE RECOMMENDATION                     │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  JSON Response to Mobile:                                       │    │
│  │  {                                                               │    │
│  │    "status": "SUCCESS",                                          │    │
│  │    "route": {                                                    │    │
│  │      "waypoints": [                                              │    │
│  │        {"latitude": 12.6700, "longitude": 123.7545},            │    │
│  │        {"latitude": 12.6710, "longitude": 123.7550},            │    │
│  │        ...                                                       │    │
│  │        {"latitude": 12.6850, "longitude": 123.7620}             │    │
│  │      ],                                                          │    │
│  │      "segments": [...],                                          │    │
│  │      "summary": {                                                │    │
│  │        "total_distance_km": 2.45,                                │    │
│  │        "total_risk_score": 0.42,                                 │    │
│  │        "average_risk": 0.021,                                    │    │
│  │        "estimated_time_minutes": 18,                             │    │
│  │        "num_segments": 20                                        │    │
│  │      },                                                          │    │
│  │      "hazards_along_route": [                                    │    │
│  │        {                                                         │    │
│  │          "hazard_type": "cracked_road",                          │    │
│  │          "severity": "MEDIUM",                                   │    │
│  │          "latitude": 12.6715,                                    │    │
│  │          "longitude": 123.7552,                                  │    │
│  │          "distance_from_route_meters": 25                        │    │
│  │        }                                                         │    │
│  │      ],                                                          │    │
│  │      "evacuation_centers_nearby": [                              │    │
│  │        {                                                         │    │
│  │          "name": "Bulan Central School",                         │    │
│  │          "latitude": 12.6840,                                    │    │
│  │          "longitude": 123.7615,                                  │    │
│  │          "capacity": 500,                                        │    │
│  │          "distance_from_end_meters": 120                         │    │
│  │        }                                                         │    │
│  │      ]                                                           │    │
│  │    }                                                             │    │
│  │  }                                                               │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                 │                                        │
│                                 ▼                                        │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  Mobile App Display:                                            │    │
│  │  • Draw route polyline on map (blue line)                       │    │
│  │  • Add hazard markers (color-coded by severity)                 │    │
│  │  • Highlight evacuation center                                  │    │
│  │  • Show bottom sheet with:                                      │    │
│  │    - Distance & time estimate                                   │    │
│  │    - Risk assessment                                            │    │
│  │    - Hazard warnings                                            │    │
│  │    - Turn-by-turn navigation (future)                           │    │
│  │  • Enable "Start Navigation" button                             │    │
│  └────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════════
                        🎯 EVACUATION COMPLETE 🎯
═══════════════════════════════════════════════════════════════════════════
```

---

## 🔄 Continuous Update Cycle

### Mobile Delta Sync (Every 6 Hours or on WiFi)

```
Mobile App (Background Service)
         │
         ▼
GET /api/v1/sync/delta/?baseline_version=42&roads_version=16
         │
         ▼
Server Checks:
  • baseline_hazards: current = 45, client = 42 → 3 updates
  • road_segments: current = 18, client = 16 → 12 updates
         │
         ▼
Response (JSON):
  • Only changed baseline hazards (version > 42)
  • Only changed road segments (version > 16)
  • Size: ~10-50 KB (compressed)
         │
         ▼
Mobile App:
  • Update Hive cache
  • Rebuild local routing graph
  • Update sync metadata
  • Ready for offline routing
```

---

## 📊 Data Size at Each Stage

```
Stage 1 (Baseline):          ~100 KB (1000 hazards)
Stage 2 (Reports):           ~1-10 KB per report
Stage 3 (Validation):        ~500 bytes per validation
Stage 4 (Approved):          Added to baseline (version++)
Stage 5 (Risk Prediction):   Updates road segments (~200 bytes each)
Stage 6 (Graph):             ~1-2 MB (complete road network)
Stage 7 (Dijkstra):          In-memory computation
Stage 8 (Route Response):    ~5-20 KB JSON

Mobile Cache (Total):        ~2-5 MB
Delta Sync (Typical):        ~10-50 KB
```

---

**Visualization Version:** 1.0  
**Last Updated:** January 29, 2026  
**Status:** Complete System Flow Documentation
