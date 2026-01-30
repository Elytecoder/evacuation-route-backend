# Quick Start Guide - Prototype 1

## 🚀 Getting Started with the Backend

This guide helps you set up and explore the evacuation route backend prototype.

---

## 📋 Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Git (optional)

---

## 🔧 Installation Steps

### Step 1: Navigate to Project Directory

```bash
cd C:\Users\elyth\evacuation-route-backend
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set Up Database (Prototype 1: SQLite)

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

### Step 5: Create Superuser (Optional - for Django Admin)

```bash
python manage.py createsuperuser
# Follow prompts to set username/password
```

### Step 6: Run Development Server

```bash
python manage.py runserver
```

Server should start at: `http://127.0.0.1:8000/`

---

## 🧪 Testing the API

### Option 1: Browser (Simple GET requests)

Visit these URLs in your browser:

```
http://127.0.0.1:8000/api/v1/hazards/baseline/
http://127.0.0.1:8000/api/v1/routing/graph-version/
```

### Option 2: Postman / Insomnia

#### Test 1: Get Baseline Hazards
```
GET http://127.0.0.1:8000/api/v1/hazards/baseline/
```

#### Test 2: Submit Hazard Report
```
POST http://127.0.0.1:8000/api/v1/hazards/report/

Body (JSON):
{
  "device_id": "test_device_123",
  "hazard_type": "flood_prone",
  "latitude": 12.6699,
  "longitude": 123.7544,
  "description": "Test flooding report",
  "reported_at": "2026-01-29T08:00:00Z",
  "has_photo": false,
  "has_video": false,
  "media_references": []
}
```

#### Test 3: Bootstrap Sync
```
GET http://127.0.0.1:8000/api/v1/sync/bootstrap/

Headers:
X-Device-ID: test_device_123
```

### Option 3: curl (Command Line)

```bash
# Get baseline hazards
curl http://127.0.0.1:8000/api/v1/hazards/baseline/

# Submit report
curl -X POST http://127.0.0.1:8000/api/v1/hazards/report/ \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "test_device_123",
    "hazard_type": "cracked_road",
    "latitude": 12.6705,
    "longitude": 123.7550,
    "description": "Road damage test",
    "reported_at": "2026-01-29T09:00:00Z"
  }'
```

---

## 📊 Adding Sample Data

### Option 1: Django Admin Interface

1. Start server: `python manage.py runserver`
2. Go to: `http://127.0.0.1:8000/admin/`
3. Login with superuser credentials
4. Add baseline hazards, road segments, etc.

### Option 2: Django Shell

```bash
python manage.py shell
```

```python
from apps.hazards.models import BaselineHazard
from datetime import datetime
from decimal import Decimal

# Create sample baseline hazard
hazard = BaselineHazard.objects.create(
    latitude=Decimal('12.6699'),
    longitude=Decimal('123.7544'),
    hazard_type='flood_prone',
    severity='HIGH',
    description='Flood-prone area near river',
    source='MDRRMO_BULAN',
    verified_by='Engineer Juan Dela Cruz',
    verified_at=datetime.now(),
    active=True,
    version=1
)

print(f"Created hazard: {hazard}")

# Create sample road nodes
from apps.routing.models import RoadNode

node1 = RoadNode.objects.create(
    latitude=Decimal('12.6700'),
    longitude=Decimal('123.7545'),
    node_type='intersection',
    name='Rizal-Bonifacio Intersection'
)

node2 = RoadNode.objects.create(
    latitude=Decimal('12.6850'),
    longitude=Decimal('123.7620'),
    node_type='evacuation_center',
    name='Bulan Central School',
    is_evacuation_center=True,
    capacity=500
)

print(f"Created nodes: {node1}, {node2}")
```

### Option 3: Load from CSV (Future Enhancement)

```bash
# Create data loading script
python manage.py shell < scripts/load_sample_data.py
```

---

## 🧠 Testing Algorithms

### Test Naive Bayes Validation

```bash
python manage.py shell
```

```python
from apps.hazards.models import CrowdsourcedReport, BaselineHazard
from apps.validation.naive_bayes import validate_report
from datetime import datetime

# Create test report
report = CrowdsourcedReport.objects.create(
    device_id='test_device',
    latitude=12.6700,
    longitude=123.7545,
    hazard_type='flood_prone',
    description='Test report',
    reported_at=datetime.now()
)

# Run validation
score, confidence, factors = validate_report(report)

print(f"Validation Score: {score}")
print(f"Confidence: {confidence}")
print(f"Factors: {factors}")
```

### Test Consensus Scoring

```python
from apps.validation.consensus import calculate_consensus_for_report

# Calculate consensus
consensus, risk_level, supporting = calculate_consensus_for_report(report)

print(f"Consensus Score: {consensus}")
print(f"Risk Level: {risk_level}")
print(f"Supporting Reports: {supporting}")
```

### Test Modified Dijkstra

```python
from apps.routing.models import RoadSegment
from apps.routing.dijkstra import calculate_route

# Calculate route (requires road network data)
result = calculate_route(
    start_lat=12.6700,
    start_lng=123.7545,
    end_lat=12.6850,
    end_lng=123.7620
)

print(f"Route Status: {result['status']}")
if result['status'] == 'SUCCESS':
    print(f"Total Risk: {result['total_risk']}")
    print(f"Total Distance: {result['total_distance']} meters")
```

---

## 📚 Exploring the Documentation

### 1. System Architecture
```bash
# Open in text editor
notepad ARCHITECTURE.md
```

### 2. API Reference
```bash
notepad API_REFERENCE.md
```

### 3. Algorithm Pseudocode
```bash
notepad docs\ALGORITHMS.md
```

### 4. Mobile Integration Guide
```bash
notepad docs\MOBILE_INTEGRATION.md
```

---

## 🔍 Inspecting the Database

### Option 1: Django Shell

```bash
python manage.py shell
```

```python
from apps.hazards.models import BaselineHazard, CrowdsourcedReport

# Count records
print(f"Baseline hazards: {BaselineHazard.objects.count()}")
print(f"Crowdsourced reports: {CrowdsourcedReport.objects.count()}")

# View recent reports
recent = CrowdsourcedReport.objects.all()[:5]
for report in recent:
    print(report)
```

### Option 2: DB Browser for SQLite

1. Download: https://sqlitebrowser.org/
2. Open file: `C:\Users\elyth\evacuation-route-backend\db.sqlite3`
3. Browse tables visually

---

## 🧹 Common Commands

### Run Tests
```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.hazards
python manage.py test apps.validation
python manage.py test apps.routing
```

### Clear Database
```bash
# Delete database file
rm db.sqlite3  # Linux/Mac
del db.sqlite3  # Windows

# Recreate
python manage.py migrate
```

### Check Code Style
```bash
# Install tools
pip install black flake8

# Format code
black apps/

# Check style
flake8 apps/
```

---

## ❌ Troubleshooting

### Issue: ModuleNotFoundError

**Solution:** Ensure virtual environment is activated
```bash
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

### Issue: Migration Errors

**Solution:** Reset migrations
```bash
python manage.py migrate --run-syncdb
```

### Issue: Port Already in Use

**Solution:** Use different port
```bash
python manage.py runserver 8080
```

### Issue: Import Errors

**Solution:** Verify PYTHONPATH
```bash
# Should be in project root
cd C:\Users\elyth\evacuation-route-backend
```

---

## 📦 Project Structure Quick Reference

```
evacuation-route-backend/
├── README.md              # Start here
├── ARCHITECTURE.md        # System design
├── API_REFERENCE.md       # API docs
├── DELIVERABLES.md        # Prototype summary
├── requirements.txt       # Dependencies
├── manage.py              # Django CLI
│
├── config/               # Django settings
│   └── settings.py
│
├── apps/                 # Application modules
│   ├── hazards/         # Hazard data
│   ├── validation/      # AI validation
│   ├── risk_prediction/ # ML risk scoring
│   ├── routing/         # Modified Dijkstra
│   ├── mdrrmo/          # Review workflow
│   └── mobile_sync/     # Mobile sync
│
└── docs/                # Documentation
    ├── ALGORITHMS.md
    ├── MOBILE_INTEGRATION.md
    └── PROJECT_STRUCTURE.md
```

---

## 🎯 What to Do Next

### For Thesis Review:
1. ✅ Read `README.md` for overview
2. ✅ Review `ARCHITECTURE.md` for design
3. ✅ Check `DELIVERABLES.md` for completeness
4. ✅ Explore `docs/ALGORITHMS.md` for algorithm details

### For Development:
1. ✅ Set up environment (follow steps above)
2. ✅ Add sample data
3. ✅ Test algorithms
4. ✅ Review API endpoints
5. ✅ Start Flutter app integration

### For Production Prep:
1. 🔄 Collect MDRRMO baseline data
2. 🔄 Collect training data
3. 🔄 Train ML models
4. 🔄 Set up PostgreSQL
5. 🔄 Deploy to staging server

---

## 🆘 Getting Help

### Documentation Hierarchy:
1. **Quick Start** (this file) - Setup & basics
2. **README.md** - System overview
3. **ARCHITECTURE.md** - Technical details
4. **API_REFERENCE.md** - Endpoint specs
5. **docs/ALGORITHMS.md** - Algorithm logic
6. **docs/MOBILE_INTEGRATION.md** - Flutter guide

### Code Comments:
- Every module has detailed docstrings
- Algorithm files include inline explanations
- Key functions have usage examples

---

**Last Updated:** January 29, 2026  
**Prototype Version:** 1.0  
**Status:** Ready to Use
