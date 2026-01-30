# API Reference - Mobile-First Evacuation Route Backend

> **PROTOTYPE 1 SCOPE**: This document defines API contracts for future implementation.
> No actual endpoints are implemented in Prototype 1.

---

## 🎯 API Design Principles

### Mobile-Optimized
- **Minimal payloads**: Only essential data
- **Pagination**: Limit response size
- **Compression**: GZip responses
- **Caching**: ETag/Last-Modified headers

### Offline-First Support
- **Delta sync**: Incremental updates
- **Versioning**: Track client sync state
- **Idempotent**: Safe to retry requests
- **Queue-friendly**: Batch operations

### RESTful Conventions
- Standard HTTP methods (GET, POST, PUT, DELETE)
- JSON request/response format
- HTTP status codes (200, 201, 400, 404, 500)
- Consistent error format

---

## 🔐 Authentication (Future Implementation)

**Not included in Prototype 1**, but planned:

```
Authorization: Bearer <JWT_TOKEN>
X-Device-ID: <ANONYMOUS_DEVICE_ID>
```

---

## 📡 Base URL

```
Production (future):  https://api.evacuation-route.ph/v1/
Development:          http://localhost:8000/api/v1/
```

---

## 🗂️ Endpoints Overview

### Hazards
- `GET /hazards/baseline/` - Get baseline MDRRMO hazards
- `POST /hazards/report/` - Submit crowdsourced report
- `GET /hazards/nearby/` - Search hazards by location

### Routing
- `POST /routing/calculate/` - Calculate safest route
- `GET /routing/graph-version/` - Get current graph version

### Mobile Sync
- `GET /sync/bootstrap/` - Initial full sync
- `GET /sync/delta/` - Incremental updates
- `POST /sync/status/` - Report device sync status

### MDRRMO (Admin)
- `GET /mdrrmo/review-queue/` - Pending reports
- `POST /mdrrmo/approve/{id}/` - Approve report
- `POST /mdrrmo/reject/{id}/` - Reject report

---

## 📋 Detailed Endpoints

### 1. Baseline Hazards

#### GET /hazards/baseline/

Get MDRRMO baseline hazard data (for mobile caching).

**Query Parameters:**
```
?since_version=<int>       # Optional: Get only updates since version
?limit=<int>               # Default: 100, Max: 1000
?offset=<int>              # Pagination offset
?bbox=<lat1,lng1,lat2,lng2> # Optional: Bounding box filter
```

**Request Example:**
```http
GET /hazards/baseline/?since_version=42&limit=100
```

**Response 200 OK:**
```json
{
    "current_version": 45,
    "count": 3,
    "next": null,
    "previous": null,
    "results": [
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "hazard_type": "flood_prone",
            "latitude": 12.6699,
            "longitude": 123.7544,
            "severity": "HIGH",
            "description": "Regular flooding during monsoon season",
            "source": "MDRRMO_BULAN",
            "verified_by": "Engineer Juan Dela Cruz",
            "verified_at": "2025-12-15T08:30:00Z",
            "active": true,
            "version": 43
        },
        {
            "id": "550e8400-e29b-41d4-a716-446655440001",
            "hazard_type": "cracked_road",
            "latitude": 12.6705,
            "longitude": 123.7550,
            "severity": "MEDIUM",
            "description": "Road surface deterioration, 2m crack",
            "source": "MDRRMO_BULAN",
            "verified_by": "Engineer Maria Santos",
            "verified_at": "2026-01-10T14:20:00Z",
            "active": true,
            "version": 44
        },
        {
            "id": "550e8400-e29b-41d4-a716-446655440002",
            "hazard_type": "falling_trees",
            "latitude": 12.6712,
            "longitude": 123.7555,
            "severity": "HIGH",
            "description": "Large acacia trees, high wind risk",
            "source": "MDRRMO_BULAN",
            "verified_by": "Forester Pedro Reyes",
            "verified_at": "2025-11-28T10:00:00Z",
            "active": true,
            "version": 45
        }
    ]
}
```

**Response Headers:**
```
ETag: "45-a3d5f8b2c1e9"
Cache-Control: public, max-age=3600
Content-Encoding: gzip
```

---

#### GET /hazards/nearby/

Search for hazards near a location.

**Query Parameters:**
```
?latitude=<float>          # Required
?longitude=<float>         # Required
?radius=<int>              # Meters, Default: 500, Max: 5000
?types=<string>            # Comma-separated hazard types
```

**Request Example:**
```http
GET /hazards/nearby/?latitude=12.6699&longitude=123.7544&radius=1000&types=flood_prone,cracked_road
```

**Response 200 OK:**
```json
{
    "search_center": {
        "latitude": 12.6699,
        "longitude": 123.7544
    },
    "radius_meters": 1000,
    "count": 5,
    "hazards": [
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "hazard_type": "flood_prone",
            "latitude": 12.6699,
            "longitude": 123.7544,
            "severity": "HIGH",
            "distance_meters": 0,
            "source": "MDRRMO_BULAN"
        },
        {
            "id": "650e8400-e29b-41d4-a716-446655440050",
            "hazard_type": "cracked_road",
            "latitude": 12.6705,
            "longitude": 123.7548,
            "severity": "MEDIUM",
            "distance_meters": 650,
            "source": "CROWDSOURCED",
            "validation_score": 0.85,
            "report_count": 3
        }
    ]
}
```

---

### 2. Crowdsourced Reports

#### POST /hazards/report/

Submit a new hazard report from mobile app.

**Request Body:**
```json
{
    "device_id": "abc123def456",
    "hazard_type": "flood_prone",
    "latitude": 12.6710,
    "longitude": 123.7560,
    "description": "Water level reached 1 meter during heavy rain",
    "reported_at": "2026-01-29T08:45:00Z",
    "has_photo": true,
    "has_video": false,
    "media_references": ["photo_abc123.jpg"]
}
```

**Hazard Types Enum:**
```
- flood_prone
- cracked_road
- impassable_road
- falling_trees
- manhole_hazard
- landslide_risk
- bridge_damage
- debris_obstruction
- other
```

**Response 201 Created:**
```json
{
    "report_id": "750e8400-e29b-41d4-a716-446655440099",
    "status": "PENDING_VALIDATION",
    "message": "Report submitted successfully",
    "validation": {
        "naive_bayes_score": 0.78,
        "confidence": "HIGH",
        "consensus_score": null,
        "supporting_reports": 0
    },
    "estimated_review_time_hours": 24
}
```

**Response 400 Bad Request:**
```json
{
    "error": "INVALID_COORDINATES",
    "message": "Latitude must be between -90 and 90",
    "field": "latitude"
}
```

**Response 429 Too Many Requests:**
```json
{
    "error": "RATE_LIMIT_EXCEEDED",
    "message": "Maximum 10 reports per hour per device",
    "retry_after_seconds": 1800
}
```

---

### 3. Routing

#### POST /routing/calculate/

Calculate safest evacuation route.

**Request Body:**
```json
{
    "start_latitude": 12.6700,
    "start_longitude": 123.7545,
    "end_latitude": 12.6850,
    "end_longitude": 123.7620,
    "prefer_evacuation_centers": true,
    "max_risk_threshold": 0.6
}
```

**Response 200 OK:**
```json
{
    "route_id": "route_abc123",
    "status": "SUCCESS",
    "route": {
        "waypoints": [
            {"latitude": 12.6700, "longitude": 123.7545, "node_id": "node_001"},
            {"latitude": 12.6710, "longitude": 123.7550, "node_id": "node_002"},
            {"latitude": 12.6720, "longitude": 123.7555, "node_id": "node_003"},
            {"latitude": 12.6850, "longitude": 123.7620, "node_id": "node_050"}
        ],
        "segments": [
            {
                "from_node": "node_001",
                "to_node": "node_002",
                "road_name": "Rizal Street",
                "distance_meters": 150,
                "risk_score": 0.15,
                "estimated_time_seconds": 120
            },
            {
                "from_node": "node_002",
                "to_node": "node_003",
                "road_name": "Bonifacio Avenue",
                "distance_meters": 200,
                "risk_score": 0.25,
                "estimated_time_seconds": 150
            }
        ],
        "summary": {
            "total_distance_meters": 2450,
            "total_distance_km": 2.45,
            "total_risk_score": 0.42,
            "average_risk": 0.021,
            "estimated_time_minutes": 18,
            "num_segments": 20
        },
        "hazards_along_route": [
            {
                "hazard_type": "cracked_road",
                "severity": "MEDIUM",
                "latitude": 12.6715,
                "longitude": 123.7552,
                "distance_from_route_meters": 25,
                "description": "Road damage near segment 3"
            }
        ],
        "evacuation_centers_nearby": [
            {
                "name": "Bulan Central School",
                "latitude": 12.6840,
                "longitude": 123.7615,
                "capacity": 500,
                "distance_from_end_meters": 120
            }
        ]
    },
    "alternatives": [
        {
            "route_id": "route_abc124",
            "total_distance_km": 3.2,
            "total_risk_score": 0.38,
            "reason": "Longer but safer"
        }
    ],
    "computed_at": "2026-01-29T09:00:00Z",
    "graph_version": 45
}
```

**Response 404 Not Found:**
```json
{
    "error": "NO_ROUTE_FOUND",
    "message": "No safe route available between given points",
    "suggestion": "Try increasing max_risk_threshold or choosing different destination"
}
```

---

#### GET /routing/graph-version/

Get current road network graph version (for mobile cache validation).

**Request Example:**
```http
GET /routing/graph-version/
```

**Response 200 OK:**
```json
{
    "graph_version": 45,
    "road_segments_version": 18,
    "last_updated": "2026-01-29T06:00:00Z",
    "total_nodes": 3542,
    "total_segments": 8967
}
```

---

### 4. Mobile Sync

#### GET /sync/bootstrap/

Initial full sync for new app install.

**Request Example:**
```http
GET /sync/bootstrap/
X-Device-ID: abc123def456
```

**Response 200 OK:**
```json
{
    "sync_id": "sync_abc123",
    "timestamp": "2026-01-29T09:00:00Z",
    "versions": {
        "baseline_hazards": 45,
        "road_segments": 18,
        "road_nodes": 12
    },
    "data": {
        "baseline_hazards": [
            {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "hazard_type": "flood_prone",
                "latitude": 12.6699,
                "longitude": 123.7544,
                "severity": "HIGH",
                "version": 43
            }
            // ... all baseline hazards
        ],
        "road_segments": [
            {
                "id": "seg_001",
                "start_node_id": "node_001",
                "end_node_id": "node_002",
                "start_lat": 12.6700,
                "start_lng": 123.7545,
                "end_lat": 12.6710,
                "end_lng": 123.7550,
                "road_name": "Rizal Street",
                "risk_score": 0.15,
                "distance_meters": 150,
                "version": 18
            }
            // ... all road segments
        ],
        "road_nodes": [
            {
                "id": "node_001",
                "latitude": 12.6700,
                "longitude": 123.7545,
                "node_type": "intersection",
                "is_evacuation_center": false
            }
            // ... all nodes
        ]
    },
    "size_bytes": 1847293,
    "checksum": "a3d5f8b2c1e9d4f7a2b6c3e8d1f5a9b4"
}
```

**Response Headers:**
```
Content-Encoding: gzip
Content-Length: 456789
```

---

#### GET /sync/delta/

Incremental sync (only changed data).

**Query Parameters:**
```
?baseline_version=<int>    # Client's current version
?roads_version=<int>       # Client's current version
```

**Request Example:**
```http
GET /sync/delta/?baseline_version=42&roads_version=16
X-Device-ID: abc123def456
```

**Response 200 OK:**
```json
{
    "sync_id": "sync_def456",
    "timestamp": "2026-01-29T09:00:00Z",
    "has_updates": true,
    "versions": {
        "baseline_hazards": {
            "current": 45,
            "client": 42,
            "updates_count": 3
        },
        "road_segments": {
            "current": 18,
            "client": 16,
            "updates_count": 12
        }
    },
    "data": {
        "baseline_hazards": [
            // Only records with version > 42
            {
                "id": "550e8400-e29b-41d4-a716-446655440001",
                "hazard_type": "cracked_road",
                "version": 44,
                "operation": "INSERT"
            },
            {
                "id": "550e8400-e29b-41d4-a716-446655440020",
                "active": false,
                "version": 45,
                "operation": "UPDATE"
            }
        ],
        "road_segments": [
            // Only records with version > 16
            {
                "id": "seg_050",
                "risk_score": 0.65,
                "version": 17,
                "operation": "UPDATE"
            }
        ]
    },
    "size_bytes": 23847,
    "checksum": "b5e9f2d6c4a8e1f3b7d2c9a6e4f1b8d5"
}
```

**Response 304 Not Modified:**
```json
{
    "has_updates": false,
    "message": "Client is up to date"
}
```

---

#### POST /sync/status/

Report device sync status (for monitoring).

**Request Body:**
```json
{
    "device_id": "abc123def456",
    "baseline_hazards_version": 45,
    "road_segments_version": 18,
    "last_sync_at": "2026-01-29T09:00:00Z",
    "sync_status": "SUCCESS",
    "app_version": "1.2.3",
    "os_version": "Android 14"
}
```

**Response 200 OK:**
```json
{
    "message": "Sync status recorded",
    "device_id": "abc123def456"
}
```

---

### 5. MDRRMO Admin Endpoints

#### GET /mdrrmo/review-queue/

Get pending crowdsourced reports for review.

**Query Parameters:**
```
?status=<string>           # PENDING, APPROVED, REJECTED
?priority=<string>         # HIGH, MEDIUM, LOW
?limit=<int>
?offset=<int>
```

**Request Example:**
```http
GET /mdrrmo/review-queue/?status=PENDING&priority=HIGH
Authorization: Bearer <MDRRMO_JWT_TOKEN>
```

**Response 200 OK:**
```json
{
    "count": 15,
    "next": "/mdrrmo/review-queue/?offset=10",
    "previous": null,
    "results": [
        {
            "report_id": "750e8400-e29b-41d4-a716-446655440099",
            "hazard_type": "flood_prone",
            "latitude": 12.6710,
            "longitude": 123.7560,
            "description": "Water level reached 1 meter",
            "reported_at": "2026-01-29T08:45:00Z",
            "device_id": "abc123def456",
            "has_photo": true,
            "validation": {
                "naive_bayes_score": 0.78,
                "confidence": "HIGH",
                "consensus_score": 0.82,
                "supporting_reports": 2,
                "factors": {
                    "proximity_to_baseline": 0.85,
                    "historical_frequency": 0.72,
                    "type_plausibility": 0.90
                }
            },
            "spatial_context": {
                "nearby_baseline_hazards": [
                    {
                        "type": "flood_prone",
                        "distance_meters": 120,
                        "severity": "HIGH"
                    }
                ],
                "road_segments_affected": 3
            },
            "priority": "HIGH",
            "review_status": "PENDING"
        }
    ]
}
```

---

#### POST /mdrrmo/approve/{report_id}/

Approve a crowdsourced report.

**Request Body:**
```json
{
    "reviewer_name": "Engineer Juan Dela Cruz",
    "notes": "Verified on-site, flooding confirmed",
    "severity": "HIGH",
    "add_to_baseline": true
}
```

**Response 200 OK:**
```json
{
    "report_id": "750e8400-e29b-41d4-a716-446655440099",
    "status": "APPROVED",
    "baseline_hazard_id": "550e8400-e29b-41d4-a716-446655440099",
    "baseline_version": 46,
    "message": "Report approved and added to baseline data",
    "actions_taken": [
        "Added to baseline_hazards",
        "Added to training_data",
        "Triggered mobile sync notification"
    ],
    "reviewed_at": "2026-01-29T10:00:00Z"
}
```

---

#### POST /mdrrmo/reject/{report_id}/

Reject a crowdsourced report.

**Request Body:**
```json
{
    "reviewer_name": "Engineer Maria Santos",
    "reason": "DUPLICATE",
    "notes": "Already reported as baseline hazard ID 550e8400-e29b-41d4-a716-446655440000"
}
```

**Rejection Reasons Enum:**
```
- DUPLICATE
- FALSE_REPORT
- INSUFFICIENT_EVIDENCE
- OUT_OF_JURISDICTION
- ALREADY_RESOLVED
- OTHER
```

**Response 200 OK:**
```json
{
    "report_id": "750e8400-e29b-41d4-a716-446655440099",
    "status": "REJECTED",
    "message": "Report rejected",
    "reviewed_at": "2026-01-29T10:00:00Z"
}
```

---

## 📊 Response Formats

### Success Response

```json
{
    "status": "success",
    "data": { ... },
    "meta": {
        "timestamp": "2026-01-29T09:00:00Z",
        "version": "v1"
    }
}
```

### Error Response

```json
{
    "status": "error",
    "error": {
        "code": "VALIDATION_ERROR",
        "message": "Invalid coordinates provided",
        "field": "latitude",
        "details": "Latitude must be between -90 and 90"
    },
    "meta": {
        "timestamp": "2026-01-29T09:00:00Z",
        "request_id": "req_abc123"
    }
}
```

### Common Error Codes

```
400 BAD_REQUEST
- VALIDATION_ERROR
- INVALID_COORDINATES
- MISSING_REQUIRED_FIELD

401 UNAUTHORIZED
- INVALID_TOKEN
- TOKEN_EXPIRED

403 FORBIDDEN
- INSUFFICIENT_PERMISSIONS

404 NOT_FOUND
- RESOURCE_NOT_FOUND
- NO_ROUTE_FOUND

429 RATE_LIMIT_EXCEEDED
- TOO_MANY_REQUESTS

500 INTERNAL_SERVER_ERROR
- SERVER_ERROR
- DATABASE_ERROR
- ML_MODEL_ERROR
```

---

## 📈 Rate Limiting

### Per Device Limits

```
Hazard Reports:     10 per hour
Route Calculations: 100 per hour
Sync Requests:      20 per hour
Search Queries:     200 per hour
```

### Response Headers

```
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 7
X-RateLimit-Reset: 1643452800
```

---

## 🔄 Pagination

### Standard Pagination

```
?limit=<int>   # Default: 50, Max: 1000
?offset=<int>  # Default: 0
```

### Response Format

```json
{
    "count": 1234,
    "next": "/api/hazards/baseline/?limit=50&offset=50",
    "previous": null,
    "results": [ ... ]
}
```

---

## 🗜️ Compression

All responses support GZip compression:

```
Request Header:
Accept-Encoding: gzip

Response Header:
Content-Encoding: gzip
```

**Typical compression ratios:**
- JSON data: 70-80% reduction
- Large arrays: 85-90% reduction

---

## 📦 Versioning

API version included in URL:
```
/api/v1/hazards/baseline/
/api/v2/hazards/baseline/  (future)
```

---

## 🧪 Testing Endpoints (Development Only)

#### POST /dev/seed-data/

Populate database with sample data.

#### POST /dev/reset-sync/{device_id}/

Reset device sync status.

#### GET /dev/graph-visualization/

Export road network as JSON for visualization.

---

**Document Version:** 1.0  
**Last Updated:** January 29, 2026  
**Status:** Prototype 1 API Definition
