# AI-Powered Mobile Application for Intelligent Evacuation Route Recommendation
## Prototype 1: Backend Foundation

> **CRITICAL**: This is a **MOBILE-FIRST** system designed for a Flutter Android application.
> This prototype focuses on **BACKEND PREPARATION ONLY** - NO UI/FRONTEND implementation.

---

## 🎯 System Overview

This backend provides the foundational infrastructure for an intelligent evacuation routing system that:
- Combines trusted MDRRMO baseline hazard data with crowdsourced reports
- Validates hazard reports using Naive Bayes probabilistic analysis
- Predicts road risk using Random Forest algorithms
- Computes safest evacuation routes using Modified Dijkstra algorithm
- Supports offline-first mobile architecture with incremental sync

---

## 🧠 Core System Flow

```
1. Baseline MDRRMO Hazard Data (Cached on Mobile)
   ↓
2. Crowdsourced Hazard Reports (User-submitted via long-press)
   ↓
3. Naive Bayes Validation + Consensus Scoring
   ↓
4. Validated Hazard Scores
   ↓
5. Random Forest Road Risk Prediction
   ↓
6. Risk-Weighted Road Network
   ↓
7. Modified Dijkstra Algorithm (Safest Path)
   ↓
8. Evacuation Route Recommendation (JSON → Mobile)
```

---

## 📱 Mobile-First Design Principles

### Offline-First Architecture
- **Baseline data is cached** on mobile device during initial sync
- **Incremental updates** download only changed/new data
- **Local computation** for route calculation when possible
- **Queue-based sync** for crowdsourced reports when connectivity returns

### Intermittent Connectivity Support
- Reports stored locally when offline, synced when online
- Versioned baseline data allows delta downloads
- Lightweight JSON APIs minimize bandwidth usage
- Compressed data transfers for poor network conditions

### Mobile API Design
- All endpoints return **mobile-optimized JSON**
- Pagination support for large datasets
- **ETag/Last-Modified** headers for efficient caching
- Minimal response payloads (only essential data)

---

## 🗂️ Data Sources

### 1. Baseline MDRRMO Data (Trusted Authority)
Pre-validated hazard data from MDRRMO Bulan:
- Cracked roads
- Impassable roads
- High risk of falling trees
- Manholes
- Flood-prone areas
- Other identified hazards

**Characteristics:**
- Trusted and authoritative
- Pre-validated (no further verification needed)
- Cached locally on mobile app
- Updated through periodic sync

### 2. Crowdsourced Hazard Reports (Community Input)
User-submitted reports via mobile app:
- **Submission method**: Long-press on map
- **Data included**:
  - Hazard type (dropdown selection)
  - Description (text)
  - GPS coordinates (auto-captured)
  - Photos/videos (metadata tracked, files uploaded separately)
  - Timestamp
  - Device ID (anonymized)

**For Prototype 1:**
- Data model defined
- Ingestion logic prepared
- Media handling is placeholder (metadata only)

---

## 🧠 Algorithmic Modules

### 1. Naive Bayes Validation Module

**Purpose:** Probabilistically validate incoming hazard reports

**Input:**
- New crowdsourced hazard report
- Baseline MDRRMO data (spatial context)
- Historical reports in vicinity
- Hazard type frequency data

**Processing:**
```
P(Valid|Features) = [P(Features|Valid) * P(Valid)] / P(Features)

Features:
- Proximity to known hazards (MDRRMO baseline)
- Historical hazard frequency at location
- Hazard type plausibility for area
- Report timing patterns (seasonal, weather-related)
- User credibility score (if repeat reporter)
```

**Output:**
- Probability score (0.0 - 1.0) of report legitimacy
- Confidence level: LOW / MEDIUM / HIGH
- Reasoning factors (for MDRRMO review)

---

### 2. Consensus Scoring Module

**Purpose:** Aggregate multiple reports for the same hazard

**Input:**
- Multiple user reports within spatial proximity (~50m radius)
- Individual Naive Bayes confidence scores
- Time clustering (reports within 24-48 hours)

**Processing:**
```
Consensus Score = weighted_average(
    individual_naive_bayes_scores,
    weights=[
        temporal_proximity_weight,
        spatial_clustering_weight,
        reporter_diversity_weight
    ]
)

Risk Classification:
- LOW: consensus_score < 0.4
- MEDIUM: 0.4 ≤ consensus_score < 0.7
- HIGH: consensus_score ≥ 0.7
```

**Output:**
- Validated hazard score (0.0 - 1.0)
- Risk classification: LOW / MEDIUM / HIGH
- Number of supporting reports
- Geographic cluster centroid

---

### 3. Random Forest Road Risk Prediction

**Purpose:** Predict risk level for each road segment

**Input Features:**
- Validated hazard scores along/near road segment
- Baseline MDRRMO hazard proximity
- Road attributes:
  - Road type (highway, local, alley)
  - Width
  - Pavement condition
  - Drainage infrastructure
  - Historical flooding
- Environmental factors:
  - Elevation
  - Slope
  - Proximity to waterways
  - Tree density

**Model:**
```
Random Forest Regressor
- Ensemble of decision trees
- Features: 15-20 road/hazard attributes
- Output: Risk score (0.0 - 1.0) per road segment
```

**Training Data:**
- Historical MDRRMO incident reports
- Past evacuation outcomes
- Road closure records
- Seasonal hazard patterns

**Output:**
- Risk score per road segment (0.0 = safest, 1.0 = most dangerous)
- Feature importance ranking
- Confidence interval

---

### 4. Modified Dijkstra Algorithm

**Purpose:** Compute SAFEST route (not shortest)

**Modifications to Classic Dijkstra:**
- Edge weight = **RISK SCORE** (not distance)
- Distance is secondary tiebreaker only
- Penalize high-risk roads exponentially
- Prefer longer, safer routes over shorter, risky ones

**Graph Representation:**
```
Node: Road intersection (lat, lng)
Edge: Road segment with attributes:
  - risk_score (primary weight)
  - distance_meters (tiebreaker)
  - traversal_time_estimate
  - road_type
  - bidirectional (boolean)
```

**Algorithm:**
```python
def modified_dijkstra(graph, start, end):
    # Priority queue: (cumulative_risk, cumulative_distance, node, path)
    
    # Weight function:
    edge_weight = risk_score^2 * 100 + distance_meters * 0.01
    
    # Find path minimizing cumulative risk
    # Break ties with shorter distance
    
    return safest_path
```

**Output:**
- Ordered list of road segments (safest route)
- Total risk score
- Total distance
- Estimated travel time
- Hazard warnings along route

---

## 🧾 MDRRMO Verification & Approval Workflow

Even with algorithmic validation, MDRRMO review is required before reports become baseline data.

### Review Queue System

**Backend Includes:**
1. **MDRRMO Dashboard Endpoint** (API only, no UI)
   - GET `/api/mdrrmo/review-queue/` - Pending reports
   - GET `/api/mdrrmo/review-queue/{id}/` - Detailed report view

2. **System-Generated Risk Analysis** (per report)
   - Naive Bayes confidence score
   - Consensus score (if multiple reports)
   - Random Forest risk prediction
   - Spatial context (nearby hazards)
   - Historical data comparison

3. **Manual Approval/Rejection Actions**
   - POST `/api/mdrrmo/approve/{id}/` - Approve report
   - POST `/api/mdrrmo/reject/{id}/` - Reject with reason
   - PUT `/api/mdrrmo/modify/{id}/` - Adjust classification

### Post-Approval Actions

Once MDRRMO approves a report:
1. **Added to baseline dataset** (becomes trusted data)
2. **Included in future training data** (improves ML models)
3. **Pushed to mobile cache sync list** (all devices download update)
4. **Historical record created** (for auditing)

---

## 🗃️ Database Schema Design

> **Note:** Prototype 1 defines schemas only - NO actual database implementation

### Design Principles
- Support **offline caching** on mobile (SQLite/Hive compatible)
- Enable **incremental sync** (versioned updates)
- Optimize for **spatial queries** (geospatial indexing)
- Allow **future scaling** (consider PostgreSQL + PostGIS)

---

### Schema: `baseline_hazards`

**Purpose:** Trusted MDRRMO hazard data (cached on mobile)

```sql
CREATE TABLE baseline_hazards (
    id UUID PRIMARY KEY,
    hazard_type VARCHAR(50) NOT NULL,  -- 'cracked_road', 'flood_prone', 'falling_trees', etc.
    latitude DECIMAL(9,6) NOT NULL,
    longitude DECIMAL(9,6) NOT NULL,
    severity VARCHAR(20) NOT NULL,     -- 'LOW', 'MEDIUM', 'HIGH'
    description TEXT,
    source VARCHAR(50) DEFAULT 'MDRRMO_BULAN',
    verified_by VARCHAR(100),          -- MDRRMO official name
    verified_at TIMESTAMP NOT NULL,
    active BOOLEAN DEFAULT TRUE,
    version INTEGER NOT NULL,          -- For incremental sync
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    
    -- Spatial index for proximity queries
    INDEX idx_geospatial ON baseline_hazards (latitude, longitude),
    INDEX idx_version ON baseline_hazards (version)
);
```

**Mobile Sync Strategy:**
- Device stores `last_synced_version`
- API request: `GET /api/hazards/baseline/?since_version=42`
- Server returns only records with `version > 42`

---

### Schema: `crowdsourced_reports`

**Purpose:** User-submitted hazard reports (pending validation)

```sql
CREATE TABLE crowdsourced_reports (
    id UUID PRIMARY KEY,
    device_id VARCHAR(100) NOT NULL,   -- Anonymized device identifier
    hazard_type VARCHAR(50) NOT NULL,
    latitude DECIMAL(9,6) NOT NULL,
    longitude DECIMAL(9,6) NOT NULL,
    description TEXT,
    reported_at TIMESTAMP NOT NULL,    -- User's device time
    received_at TIMESTAMP DEFAULT NOW(), -- Server receipt time
    
    -- Validation scores
    naive_bayes_score DECIMAL(3,2),    -- 0.00 - 1.00
    naive_bayes_confidence VARCHAR(20), -- 'LOW', 'MEDIUM', 'HIGH'
    consensus_score DECIMAL(3,2),       -- 0.00 - 1.00
    consensus_count INTEGER DEFAULT 1,  -- Number of supporting reports
    
    -- MDRRMO review
    review_status VARCHAR(20) DEFAULT 'PENDING', -- 'PENDING', 'APPROVED', 'REJECTED'
    reviewed_by VARCHAR(100),
    reviewed_at TIMESTAMP,
    review_notes TEXT,
    
    -- Media metadata (actual files handled separately)
    has_photo BOOLEAN DEFAULT FALSE,
    has_video BOOLEAN DEFAULT FALSE,
    media_references TEXT[],           -- Array of file keys/URLs
    
    INDEX idx_status ON crowdsourced_reports (review_status),
    INDEX idx_geospatial ON crowdsourced_reports (latitude, longitude),
    INDEX idx_reported_at ON crowdsourced_reports (reported_at)
);
```

---

### Schema: `validation_scores`

**Purpose:** Detailed validation analysis per report

```sql
CREATE TABLE validation_scores (
    id UUID PRIMARY KEY,
    report_id UUID REFERENCES crowdsourced_reports(id),
    
    -- Naive Bayes components
    prior_probability DECIMAL(3,2),
    likelihood_score DECIMAL(3,2),
    posterior_probability DECIMAL(3,2),
    
    -- Contributing factors (JSON for flexibility)
    factors JSONB,  -- {
                    --   "proximity_to_baseline": 0.85,
                    --   "historical_frequency": 0.62,
                    --   "type_plausibility": 0.91,
                    --   "temporal_pattern": 0.74
                    -- }
    
    -- Consensus details
    nearby_reports_count INTEGER,
    spatial_cluster_radius_meters INTEGER,
    temporal_window_hours INTEGER,
    
    computed_at TIMESTAMP DEFAULT NOW(),
    model_version VARCHAR(20),         -- Track ML model version used
    
    INDEX idx_report ON validation_scores (report_id)
);
```

---

### Schema: `road_segments`

**Purpose:** Road network graph with risk scores

```sql
CREATE TABLE road_segments (
    id UUID PRIMARY KEY,
    
    -- Geometry
    start_node_id UUID NOT NULL,       -- References road_nodes
    end_node_id UUID NOT NULL,
    start_lat DECIMAL(9,6) NOT NULL,
    start_lng DECIMAL(9,6) NOT NULL,
    end_lat DECIMAL(9,6) NOT NULL,
    end_lng DECIMAL(9,6) NOT NULL,
    geometry_line JSONB,               -- Full polyline for curved roads
    
    -- Road attributes
    road_name VARCHAR(200),
    road_type VARCHAR(50),             -- 'highway', 'local', 'alley', 'bridge'
    width_meters DECIMAL(4,1),
    pavement_condition VARCHAR(20),    -- 'good', 'fair', 'poor'
    has_drainage BOOLEAN DEFAULT FALSE,
    bidirectional BOOLEAN DEFAULT TRUE,
    
    -- Risk scoring
    base_risk_score DECIMAL(3,2),      -- Static risk from attributes
    dynamic_risk_score DECIMAL(3,2),   -- Updated with hazard changes
    last_risk_update TIMESTAMP,
    
    -- Distance
    length_meters DECIMAL(8,2),
    
    version INTEGER NOT NULL,          -- For mobile sync
    
    INDEX idx_nodes ON road_segments (start_node_id, end_node_id),
    INDEX idx_geospatial ON road_segments (start_lat, start_lng, end_lat, end_lng),
    INDEX idx_version ON road_segments (version)
);
```

---

### Schema: `road_nodes`

**Purpose:** Intersections/junctions in road network

```sql
CREATE TABLE road_nodes (
    id UUID PRIMARY KEY,
    latitude DECIMAL(9,6) NOT NULL,
    longitude DECIMAL(9,6) NOT NULL,
    node_type VARCHAR(50),             -- 'intersection', 'dead_end', 'evacuation_center'
    name VARCHAR(200),
    
    -- For evacuation centers
    is_evacuation_center BOOLEAN DEFAULT FALSE,
    capacity INTEGER,
    
    INDEX idx_geospatial ON road_nodes (latitude, longitude)
);
```

---

### Schema: `risk_weighted_graph`

**Purpose:** Pre-computed graph for routing (performance optimization)

```sql
CREATE TABLE risk_weighted_graph (
    id UUID PRIMARY KEY,
    graph_version INTEGER NOT NULL,
    segment_id UUID REFERENCES road_segments(id),
    
    -- Dijkstra weights
    risk_weight DECIMAL(10,4),         -- risk_score^2 * 100 + distance * 0.01
    distance_weight DECIMAL(8,2),
    
    -- Adjacent segments (for fast graph traversal)
    adjacent_segments JSONB,           -- Array of connected segment IDs
    
    computed_at TIMESTAMP DEFAULT NOW(),
    
    INDEX idx_version ON risk_weighted_graph (graph_version),
    INDEX idx_segment ON risk_weighted_graph (segment_id)
);
```

---

### Schema: `training_data`

**Purpose:** Historical data for ML model training

```sql
CREATE TABLE training_data (
    id UUID PRIMARY KEY,
    
    -- Features (input)
    segment_id UUID,
    hazard_proximity DECIMAL(3,2),
    road_type VARCHAR(50),
    road_width DECIMAL(4,1),
    pavement_condition VARCHAR(20),
    has_drainage BOOLEAN,
    elevation_meters INTEGER,
    slope_degrees DECIMAL(4,1),
    distance_to_waterway_meters INTEGER,
    tree_density VARCHAR(20),          -- 'low', 'medium', 'high'
    historical_incidents_count INTEGER,
    
    -- Label (output)
    actual_risk_score DECIMAL(3,2),    -- Ground truth from incidents
    
    -- Metadata
    incident_date DATE,
    incident_type VARCHAR(50),
    severity VARCHAR(20),
    
    created_at TIMESTAMP DEFAULT NOW(),
    
    INDEX idx_segment ON training_data (segment_id)
);
```

---

### Schema: `model_metadata`

**Purpose:** Track ML model versions and performance

```sql
CREATE TABLE model_metadata (
    id UUID PRIMARY KEY,
    model_type VARCHAR(50),            -- 'naive_bayes', 'random_forest', 'consensus'
    model_version VARCHAR(20) NOT NULL,
    
    -- Training info
    trained_at TIMESTAMP NOT NULL,
    training_dataset_size INTEGER,
    training_duration_seconds INTEGER,
    
    -- Performance metrics
    accuracy DECIMAL(4,3),
    precision_score DECIMAL(4,3),
    recall_score DECIMAL(4,3),
    f1_score DECIMAL(4,3),
    
    -- Model file reference
    model_file_path VARCHAR(500),      -- Pickled model location
    
    is_active BOOLEAN DEFAULT FALSE,   -- Currently deployed model
    
    INDEX idx_active ON model_metadata (model_type, is_active)
);
```

---

### Schema: `sync_metadata`

**Purpose:** Track mobile device sync status

```sql
CREATE TABLE sync_metadata (
    id UUID PRIMARY KEY,
    device_id VARCHAR(100) NOT NULL,
    
    -- Sync versions
    baseline_hazards_version INTEGER DEFAULT 0,
    road_segments_version INTEGER DEFAULT 0,
    
    last_sync_at TIMESTAMP,
    sync_status VARCHAR(20),           -- 'SUCCESS', 'PARTIAL', 'FAILED'
    
    -- Device info (for debugging)
    app_version VARCHAR(20),
    os_version VARCHAR(50),
    
    INDEX idx_device ON sync_metadata (device_id)
);
```

---

## 🛠️ Tech Stack (Module Structure Only)

```
Backend Framework:     Django 5.x + Django REST Framework
AI/ML:                 Python 3.11+ with scikit-learn, NumPy, pandas
Database (design):     PostgreSQL 15+ with PostGIS extension
Task Queue:            Celery (for async ML processing)
Caching:               Redis (for API response caching)

Mobile Client (future): Flutter + Dart
Mobile Cache (future):  Hive / SQLite
Map Rendering (future): Mapbox / Google Maps Flutter SDK
```

**Prototype 1 Scope:**
- Django project structure defined
- Module skeletons created
- Algorithm pseudocode documented
- NO deployment, authentication, or production config

---

## 📦 Expected Deliverables

### 1. Backend Folder Structure
```
evacuation-route-backend/
├── manage.py
├── requirements.txt
├── README.md (this file)
├── ARCHITECTURE.md
├── API_REFERENCE.md
│
├── config/                      # Django project settings
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── apps/
│   ├── hazards/                 # Hazard data management
│   │   ├── models.py           # Baseline & crowdsourced models
│   │   ├── serializers.py      # Mobile-optimized JSON
│   │   ├── views.py            # API endpoints
│   │   ├── services.py         # Business logic
│   │   └── tests.py
│   │
│   ├── validation/              # Naive Bayes & Consensus
│   │   ├── naive_bayes.py      # Validation algorithm
│   │   ├── consensus.py        # Consensus scoring
│   │   ├── models.py           # Validation scores
│   │   └── tests.py
│   │
│   ├── risk_prediction/         # Random Forest module
│   │   ├── models.py           # Training data schemas
│   │   ├── predictor.py        # Random Forest logic
│   │   ├── training.py         # Model training pipeline
│   │   ├── features.py         # Feature engineering
│   │   └── tests.py
│   │
│   ├── routing/                 # Modified Dijkstra
│   │   ├── models.py           # Road network schemas
│   │   ├── graph.py            # Graph construction
│   │   ├── dijkstra.py         # Safest path algorithm
│   │   ├── services.py         # Route computation
│   │   └── tests.py
│   │
│   ├── mdrrmo/                  # MDRRMO review system
│   │   ├── models.py           # Review queue
│   │   ├── serializers.py      # Review API
│   │   ├── views.py            # Review endpoints
│   │   └── tests.py
│   │
│   └── mobile_sync/             # Mobile cache sync
│       ├── models.py           # Sync metadata
│       ├── views.py            # Delta sync endpoints
│       ├── services.py         # Versioning logic
│       └── tests.py
│
├── ml_models/                   # Trained model storage
│   ├── naive_bayes/
│   ├── random_forest/
│   └── model_versions.json
│
├── data/                        # Training/test data
│   ├── mdrrmo_baseline/
│   ├── training_datasets/
│   └── sample_reports/
│
└── docs/
    ├── ALGORITHMS.md           # Algorithm pseudocode
    ├── DATA_MODELS.md          # Schema definitions
    ├── MOBILE_INTEGRATION.md   # Flutter integration guide
    └── SYNC_PROTOCOL.md        # Offline sync specification
```

### 2. Module Breakdown
Each module is self-contained with clear responsibilities

### 3. Data Models
All schemas defined (see above)

### 4. Algorithm Pseudocode
Detailed implementations provided in code comments

### 5. Training Data Format Definitions
See `data/` structure

### 6. Clear Separation
- **Server-side:** Validation, training, risk computation, MDRRMO review
- **Mobile-side (future):** Route display, hazard reporting, offline routing

---

## 📱 Mobile Integration Notes

### How Flutter App Will Use This Backend

#### Initial App Launch
1. **Bootstrap sync**: Download baseline MDRRMO data
2. **Cache locally**: Store in Hive/SQLite
3. **Build local graph**: Road network for offline routing

#### Hazard Reporting Flow
1. User long-presses map → GPS captured
2. User selects hazard type + description
3. **If online**: POST to `/api/hazards/report/`
4. **If offline**: Store in local queue
5. Background sync when connectivity returns

#### Route Calculation
1. User selects start/destination
2. **Check for updates**: GET `/api/routing/latest-version/`
3. **If outdated**: Download delta updates
4. **Compute route**: Run Modified Dijkstra on-device OR call API
5. Display route with hazard markers

#### Periodic Sync
- Background task (every 6 hours or on WiFi)
- GET `/api/sync/delta/?baseline_version=X&roads_version=Y`
- Download only changed data
- Update local cache

---

## ⚠️ Prototype 1 Limitations

**NOT INCLUDED:**
- ❌ UI/Frontend
- ❌ Mobile app (Flutter)
- ❌ Authentication/authorization
- ❌ Real deployment configuration
- ❌ Live map rendering
- ❌ Actual media upload/storage
- ❌ Production database setup
- ❌ API rate limiting
- ❌ Monitoring/logging infrastructure

**INCLUDED:**
- ✅ Backend module structure
- ✅ Algorithm definitions (pseudocode + Python skeletons)
- ✅ Database schema design
- ✅ Data pipeline architecture
- ✅ Mobile-first API design principles
- ✅ Offline-first sync strategy
- ✅ Training data format specifications

---

## 🚀 Next Steps (Future Prototypes)

### Prototype 2: Algorithm Implementation & Training
- Implement Naive Bayes validation
- Train Random Forest model with sample data
- Validate consensus scoring logic
- Test Modified Dijkstra with sample road network

### Prototype 3: API Development
- Build RESTful endpoints
- Implement mobile sync protocol
- Add authentication
- Performance testing

### Prototype 4: Flutter Mobile App
- Build UI/UX
- Implement offline caching
- Integrate map rendering
- End-to-end testing

---

## 📄 License

[Specify thesis/academic use]

## 👥 Contributors

MDRRMO Bulan, Sorsogon - Baseline hazard data provider

---

**Last Updated:** January 29, 2026
**Prototype Version:** 1.0
**Status:** Architecture Definition Phase
