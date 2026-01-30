# Project Structure Visualization

## Complete Backend Directory Tree

```
evacuation-route-backend/
│
├── README.md                          # Project overview & architecture
├── ARCHITECTURE.md                    # Technical architecture details
├── API_REFERENCE.md                   # Complete API documentation
├── requirements.txt                   # Python dependencies
├── manage.py                          # Django management script
│
├── config/                            # Django project configuration
│   ├── __init__.py
│   ├── settings.py                   # Settings (mobile-optimized)
│   ├── urls.py                       # URL routing
│   └── wsgi.py                       # WSGI config
│
├── apps/                              # Application modules
│   │
│   ├── hazards/                      # Hazard data management
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── models.py                # BaselineHazard, CrowdsourcedReport
│   │   ├── serializers.py           # Mobile-optimized JSON
│   │   ├── views.py                 # REST API endpoints
│   │   ├── urls.py
│   │   └── tests.py
│   │
│   ├── validation/                   # ML validation algorithms
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── models.py                # ValidationScore
│   │   ├── naive_bayes.py           # Naive Bayes validator
│   │   ├── consensus.py             # Consensus scoring
│   │   └── tests.py
│   │
│   ├── risk_prediction/              # Random Forest predictor
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── models.py                # TrainingData, ModelMetadata
│   │   ├── predictor.py             # Random Forest risk prediction
│   │   ├── training.py              # Model training pipeline
│   │   ├── features.py              # Feature engineering
│   │   └── tests.py
│   │
│   ├── routing/                      # Modified Dijkstra routing
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── models.py                # RoadNode, RoadSegment, RiskWeightedGraph
│   │   ├── dijkstra.py              # Modified Dijkstra algorithm
│   │   ├── services.py              # Route enrichment
│   │   ├── views.py                 # Route calculation API
│   │   ├── urls.py
│   │   └── tests.py
│   │
│   ├── mdrrmo/                       # MDRRMO review workflow
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── models.py                # (Uses CrowdsourcedReport)
│   │   ├── views.py                 # Approve/reject endpoints
│   │   ├── urls.py
│   │   └── tests.py
│   │
│   └── mobile_sync/                  # Mobile delta sync
│       ├── __init__.py
│       ├── apps.py
│       ├── models.py                # SyncMetadata
│       ├── views.py                 # Bootstrap/delta sync APIs
│       ├── urls.py
│       └── tests.py
│
├── ml_models/                         # Trained ML models (future)
│   ├── naive_bayes/
│   │   ├── model_v1.0.pkl
│   │   ├── scaler_v1.0.pkl
│   │   ├── feature_config.json
│   │   └── metrics.json
│   │
│   └── random_forest/
│       ├── model_v1.0.pkl
│       ├── scaler_v1.0.pkl
│       ├── feature_importances.json
│       ├── feature_config.json
│       └── metrics.json
│
├── data/                              # Training & sample data
│   ├── mdrrmo_baseline/
│   │   └── bulan_baseline_hazards.csv
│   │
│   ├── training_datasets/
│   │   ├── road_risk_training.csv
│   │   └── validation_training.csv
│   │
│   └── sample_reports/
│       └── test_crowdsourced_reports.json
│
└── docs/                              # Documentation
    ├── ALGORITHMS.md                 # Pseudocode for all algorithms
    ├── MOBILE_INTEGRATION.md         # Flutter integration guide
    └── PROJECT_STRUCTURE.md          # This file
```

---

## Module Responsibilities

### 🗂️ hazards/
**Purpose:** Core data management for baseline and crowdsourced hazards

**Key Files:**
- `models.py`: Database schemas for hazards
- `views.py`: API endpoints for hazard CRUD operations
- `serializers.py`: Mobile-optimized JSON serialization

**Mobile Integration:**
- Provides baseline hazards for caching
- Receives crowdsourced reports
- Supports delta sync with versioning

---

### 🧠 validation/
**Purpose:** AI-powered validation of crowdsourced reports

**Key Files:**
- `naive_bayes.py`: Probabilistic validation algorithm
- `consensus.py`: Multi-report aggregation logic
- `models.py`: Store validation analysis results

**Algorithms:**
1. Naive Bayes: P(Valid|Features) calculation
2. Consensus: Spatial + temporal clustering

**Output:**
- Validation score [0.0 - 1.0]
- Confidence level [LOW/MEDIUM/HIGH]
- Contributing factors (for MDRRMO review)

---

### 🎯 risk_prediction/
**Purpose:** Machine learning for road risk scoring

**Key Files:**
- `predictor.py`: Random Forest inference
- `training.py`: Model training pipeline
- `features.py`: Feature engineering
- `models.py`: Training data schemas

**ML Pipeline:**
1. Extract 15+ features per road segment
2. Train Random Forest Regressor
3. Predict risk scores [0.0 - 1.0]
4. Update road network periodically

---

### 🛣️ routing/
**Purpose:** Safest path calculation using Modified Dijkstra

**Key Files:**
- `dijkstra.py`: Core routing algorithm
- `services.py`: Route enrichment (hazard warnings)
- `models.py`: Road network graph

**Algorithm:**
```
Edge Weight = (risk_score^2 × 100) + (distance × 0.01)
```

**Features:**
- Risk-dominant weighting
- Path optimization
- Hazard avoidance
- Evacuation center proximity

---

### 🏛️ mdrrmo/
**Purpose:** Review queue and approval workflow

**Key Files:**
- `views.py`: Review API endpoints
- Approve/reject actions
- Version increment on approval

**Workflow:**
1. MDRRMO reviews pending reports
2. See validation scores + spatial context
3. Approve → Add to baseline + training data
4. Reject → Mark as invalid

---

### 📱 mobile_sync/
**Purpose:** Efficient data synchronization for Flutter app

**Key Files:**
- `views.py`: Bootstrap & delta sync endpoints
- `models.py`: Track device sync status

**Sync Types:**
1. **Bootstrap**: Full initial download (~1-2 MB)
2. **Delta**: Incremental updates (~10-50 KB)

**Versioning Strategy:**
- Each table has version field
- Clients track last synced version
- Server returns only changed records

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     MOBILE APP (FLUTTER)                     │
│                                                              │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │ Map UI       │    │ Report Form  │    │ Route Display│  │
│  │ (Mapbox)     │    │ (Long-press) │    │ (Polyline)   │  │
│  └───────┬──────┘    └───────┬──────┘    └───────┬──────┘  │
│          │                   │                    │         │
│  ┌───────▼───────────────────▼────────────────────▼──────┐  │
│  │           LOCAL CACHE (HIVE / SQLITE)                 │  │
│  │  - Baseline hazards (cached)                          │  │
│  │  - Road segments (cached)                             │  │
│  │  - Pending reports (queue)                            │  │
│  └───────────────────────┬───────────────────────────────┘  │
└──────────────────────────┼───────────────────────────────────┘
                           │
                    ┌──────▼──────┐
                    │   INTERNET  │
                    └──────┬──────┘
                           │
┌──────────────────────────▼───────────────────────────────────┐
│                    DJANGO BACKEND (API)                      │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                     URL ROUTER                         │  │
│  │  /api/v1/hazards/     → hazards.views                 │  │
│  │  /api/v1/routing/     → routing.views                 │  │
│  │  /api/v1/sync/        → mobile_sync.views             │  │
│  │  /api/v1/mdrrmo/      → mdrrmo.views                  │  │
│  └────────────────┬───────────────────────────────────────┘  │
│                   │                                          │
│  ┌────────────────▼───────────────────────────────────────┐  │
│  │                 BUSINESS LOGIC LAYER                   │  │
│  │                                                        │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌────────────┐  │  │
│  │  │ Validation   │  │ Risk         │  │ Routing    │  │  │
│  │  │ (Naive Bayes)│  │ (Random      │  │ (Dijkstra) │  │  │
│  │  │ (Consensus)  │  │  Forest)     │  │            │  │  │
│  │  └──────────────┘  └──────────────┘  └────────────┘  │  │
│  └────────────────┬───────────────────────────────────────┘  │
│                   │                                          │
│  ┌────────────────▼───────────────────────────────────────┐  │
│  │              DATABASE LAYER (PostgreSQL)               │  │
│  │                                                        │  │
│  │  baseline_hazards    crowdsourced_reports             │  │
│  │  road_segments       road_nodes                       │  │
│  │  training_data       model_metadata                   │  │
│  │  validation_scores   sync_metadata                    │  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
                           │
                    ┌──────▼──────┐
                    │ ML MODELS   │
                    │ (Pickle)    │
                    └─────────────┘
```

---

## API Endpoint Summary

### Hazards Module
```
GET    /api/v1/hazards/baseline/              # List baseline hazards
GET    /api/v1/hazards/baseline/nearby/       # Search by location
POST   /api/v1/hazards/report/                # Submit crowdsourced report
```

### Routing Module
```
POST   /api/v1/routing/calculate/             # Calculate safest route
GET    /api/v1/routing/graph-version/         # Get graph version
```

### Mobile Sync Module
```
GET    /api/v1/sync/bootstrap/                # Initial full sync
GET    /api/v1/sync/delta/                    # Incremental updates
POST   /api/v1/sync/status/                   # Report sync status
```

### MDRRMO Module (Admin)
```
GET    /api/v1/mdrrmo/review-queue/           # Pending reports
POST   /api/v1/mdrrmo/approve/{id}/           # Approve report
POST   /api/v1/mdrrmo/reject/{id}/            # Reject report
```

---

## Database Schema Summary

### Core Tables

#### baseline_hazards
- Trusted MDRRMO data
- Cached on mobile
- Version-tracked

#### crowdsourced_reports
- User-submitted reports
- Pending MDRRMO review
- Validation scores attached

#### road_segments
- Road network edges
- Risk scores (dynamic)
- Version-tracked

#### road_nodes
- Road network nodes
- Evacuation centers flagged

#### validation_scores
- Naive Bayes analysis
- Consensus details
- Linked to reports

#### training_data
- Historical incidents
- Feature vectors
- Ground truth labels

#### model_metadata
- ML model versions
- Performance metrics
- Active model tracking

#### sync_metadata
- Per-device sync state
- Version tracking
- Last sync timestamp

---

## Technology Stack Summary

### Backend
- **Framework**: Django 5.0 + Django REST Framework
- **Language**: Python 3.11+
- **Database**: PostgreSQL 15+ (with PostGIS)
- **ML**: scikit-learn, NumPy, pandas
- **Task Queue**: Celery + Redis
- **Caching**: Redis

### Mobile (Future)
- **Framework**: Flutter + Dart
- **Local Storage**: Hive / SQLite
- **HTTP**: Dio
- **Maps**: Mapbox / Google Maps
- **State**: Provider / Riverpod

### Deployment (Future)
- **Server**: AWS EC2 / DigitalOcean
- **Database**: AWS RDS PostgreSQL
- **Storage**: AWS S3 (for media)
- **Cache**: AWS ElastiCache
- **CDN**: CloudFlare

---

## File Sizes Reference

### Source Code
```
Python source:      ~15-20 KB per module
Total backend:      ~150-200 KB
Documentation:      ~100 KB
```

### Data
```
ML models:          ~5-10 MB per model
Training data:      ~10-50 MB (depends on history)
Sample data:        ~1-5 MB
```

### Mobile Cache
```
Bootstrap sync:     1-2 MB
Delta sync:         10-50 KB per update
Local DB:           2-5 MB
```

---

**Document Version:** 1.0  
**Last Updated:** January 29, 2026  
**Status:** Prototype 1 Structure Documentation
