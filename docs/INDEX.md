# 📚 Documentation Index

Welcome to the AI-Powered Mobile Application for Intelligent Evacuation Route Recommendation backend.

This index helps you navigate all documentation files.

---

## 🚀 Getting Started (Read These First)

### 1. **README.md** ⭐ START HERE
- System overview
- Core flow diagram
- Data sources explanation
- Algorithm summaries
- Database schemas
- Mobile integration overview
- Tech stack

### 2. **QUICKSTART.md** 🏃‍♂️ 
- Installation instructions
- Environment setup
- Running the server
- Testing APIs
- Adding sample data
- Common commands
- Troubleshooting

### 3. **DELIVERABLES.md** ✅
- Complete list of what's been built
- Module status summary
- Algorithm readiness matrix
- What works vs what needs work
- Next steps roadmap

---

## 🏗️ Architecture & Design

### 4. **ARCHITECTURE.md** 🎯
- Design philosophy (mobile-first)
- Data flow architecture
- Database architecture & schemas
- ML model architecture
- Modified Dijkstra details
- Mobile sync protocol
- Performance considerations
- Scalability planning

### 5. **docs/SYSTEM_FLOW.md** 📊
- Complete visual flow (baseline → route)
- Step-by-step process with diagrams
- Data size at each stage
- Continuous update cycle
- Best for understanding overall system

---

## 🔌 API Documentation

### 6. **API_REFERENCE.md** 📡
- Complete endpoint specifications
- Request/response examples
- Authentication (future)
- Error codes & handling
- Rate limiting
- Pagination
- Compression
- All 15+ endpoints documented

**Quick Reference:**
```
Hazards:    /api/v1/hazards/baseline/, /api/v1/hazards/report/
Routing:    /api/v1/routing/calculate/, /api/v1/routing/graph-version/
Sync:       /api/v1/sync/bootstrap/, /api/v1/sync/delta/
MDRRMO:     /api/v1/mdrrmo/review-queue/, /api/v1/mdrrmo/approve/{id}/
```

---

## 🧠 Algorithm Documentation

### 7. **docs/ALGORITHMS.md** 🤖
- Detailed pseudocode for all algorithms
- Mathematical foundations
- Implementation notes

**Algorithms Covered:**
1. **Naive Bayes Validation**
   - Probabilistic report validation
   - Feature extraction
   - Confidence scoring
   
2. **Consensus Scoring**
   - Spatial clustering
   - Temporal weighting
   - Reporter diversity
   
3. **Random Forest Risk Prediction**
   - Feature engineering (15+ features)
   - Training pipeline
   - Risk score calculation
   
4. **Modified Dijkstra Algorithm**
   - Risk-weighted pathfinding
   - Edge weight calculation
   - Graph construction
   
5. **Route Enrichment**
   - Hazard warnings
   - Evacuation centers
   
6. **Mobile Delta Sync**
   - Incremental updates
   - Version tracking

---

## 📱 Mobile Integration

### 8. **docs/MOBILE_INTEGRATION.md** 📲
- Flutter integration guide
- Complete code examples (Dart)
- Hive cache structure
- Sync workflows
- Offline-first strategies
- Performance optimizations

**Topics Covered:**
- Initial app launch & bootstrap
- Hazard reporting flow (online/offline)
- Route calculation (server/client)
- Periodic delta sync
- Local storage (Hive boxes)
- Push notifications (future)

---

## 🗂️ Project Structure

### 9. **docs/PROJECT_STRUCTURE.md** 📁
- Complete directory tree
- Module responsibilities
- Data flow diagram
- API endpoint summary
- Database schema summary
- Technology stack
- File size references

**Quick Module Overview:**
```
apps/hazards/           - Hazard data management
apps/validation/        - AI validation (Naive Bayes, Consensus)
apps/risk_prediction/   - ML risk scoring (Random Forest)
apps/routing/           - Modified Dijkstra routing
apps/mdrrmo/            - MDRRMO review workflow
apps/mobile_sync/       - Mobile delta sync
```

---

## 📖 By User Type

### 👨‍🎓 For Thesis Review / Academic Advisor

**Read in this order:**
1. ✅ `README.md` - System overview
2. ✅ `DELIVERABLES.md` - What's been completed
3. ✅ `ARCHITECTURE.md` - Technical design
4. ✅ `docs/ALGORITHMS.md` - Algorithm details
5. ✅ `docs/SYSTEM_FLOW.md` - Visual walkthrough

**Focus areas:**
- Novel algorithm combination (Naive Bayes + Consensus + Random Forest + Modified Dijkstra)
- Mobile-first disaster response innovation
- Offline-first architecture
- Community-driven data validation

---

### 👨‍💻 For Backend Developer

**Read in this order:**
1. ✅ `QUICKSTART.md` - Setup environment
2. ✅ `ARCHITECTURE.md` - System design
3. ✅ `docs/PROJECT_STRUCTURE.md` - Code organization
4. ✅ `API_REFERENCE.md` - Endpoint specs
5. ✅ `docs/ALGORITHMS.md` - Algorithm implementation

**Then explore:**
- `apps/*/models.py` - Database schemas
- `apps/*/views.py` - API implementations
- `apps/*/serializers.py` - JSON formatting

**Next steps:**
- Set up PostgreSQL (replace SQLite)
- Collect MDRRMO baseline data
- Collect training data
- Train Random Forest model
- Deploy to staging server

---

### 📱 For Mobile Developer (Flutter)

**Read in this order:**
1. ✅ `README.md` - System overview
2. ✅ `API_REFERENCE.md` - API contracts
3. ✅ `docs/MOBILE_INTEGRATION.md` - Flutter guide
4. ✅ `docs/SYSTEM_FLOW.md` - Data flow

**Focus on:**
- Bootstrap sync implementation
- Delta sync logic
- Hive cache structure
- Offline queueing
- Route display

**API endpoints to integrate:**
```dart
// Bootstrap sync
GET /api/v1/sync/bootstrap/

// Delta sync
GET /api/v1/sync/delta/?baseline_version=X&roads_version=Y

// Submit report
POST /api/v1/hazards/report/

// Calculate route
POST /api/v1/routing/calculate/
```

---

### 🏛️ For MDRRMO Official

**Read in this order:**
1. ✅ `README.md` - System overview (focus on MDRRMO section)
2. ✅ `docs/SYSTEM_FLOW.md` - See your role in the process

**Your workflow:**
1. Access review queue: `GET /api/v1/mdrrmo/review-queue/`
2. See reports with:
   - Validation scores (AI-generated)
   - Spatial context
   - Supporting reports
   - Photos/videos
3. Approve: `POST /api/v1/mdrrmo/approve/{id}/`
   - Adds to baseline hazards
   - Updates mobile devices
4. Reject: `POST /api/v1/mdrrmo/reject/{id}/`
   - Mark as invalid
   - Provide reason

**Your data contribution:**
- Baseline hazard data (CSV format)
- Historical incident records (for ML training)
- Road network data (if available)

---

## 🗺️ Documentation Map

```
evacuation-route-backend/
│
├── README.md              ⭐ START: System overview
├── QUICKSTART.md          🏃 Setup & installation
├── DELIVERABLES.md        ✅ What's completed
├── ARCHITECTURE.md        🎯 Technical design
├── API_REFERENCE.md       📡 Complete API docs
│
└── docs/
    ├── INDEX.md           📚 This file
    ├── ALGORITHMS.md      🤖 Algorithm pseudocode
    ├── MOBILE_INTEGRATION.md 📲 Flutter guide
    ├── PROJECT_STRUCTURE.md 📁 Code organization
    └── SYSTEM_FLOW.md     📊 Visual flow diagrams
```

---

## 🔍 Quick Search Guide

### Looking for...

**"How do I set up the project?"**
→ `QUICKSTART.md`

**"What algorithms are used?"**
→ `docs/ALGORITHMS.md`

**"How does the mobile app integrate?"**
→ `docs/MOBILE_INTEGRATION.md`

**"What API endpoints are available?"**
→ `API_REFERENCE.md`

**"How does the system flow work end-to-end?"**
→ `docs/SYSTEM_FLOW.md`

**"Where is the Naive Bayes code?"**
→ `apps/validation/naive_bayes.py`

**"Where is the Modified Dijkstra code?"**
→ `apps/routing/dijkstra.py`

**"How are database schemas defined?"**
→ `apps/*/models.py` + `ARCHITECTURE.md`

**"What's the mobile sync protocol?"**
→ `docs/MOBILE_INTEGRATION.md` (sync sections)

**"What files were delivered?"**
→ `DELIVERABLES.md`

---

## 📊 File Size Reference

```
Documentation:
  README.md              ~30 KB
  ARCHITECTURE.md        ~40 KB
  API_REFERENCE.md       ~50 KB
  DELIVERABLES.md        ~25 KB
  QUICKSTART.md          ~20 KB
  docs/ALGORITHMS.md     ~35 KB
  docs/MOBILE_INTEGRATION.md  ~40 KB
  docs/PROJECT_STRUCTURE.md   ~30 KB
  docs/SYSTEM_FLOW.md    ~25 KB
  Total Documentation:   ~295 KB

Source Code:
  apps/*                 ~150 KB
  config/*               ~10 KB
  Total Code:            ~160 KB

Grand Total:             ~455 KB
```

---

## 🎯 Learning Paths

### Path 1: Quick Overview (15 minutes)
1. `README.md` (main sections)
2. `docs/SYSTEM_FLOW.md` (visual flow)
3. `DELIVERABLES.md` (summary)

### Path 2: Technical Deep Dive (2-3 hours)
1. `README.md`
2. `ARCHITECTURE.md`
3. `docs/ALGORITHMS.md`
4. `API_REFERENCE.md`
5. Explore source code in `apps/`

### Path 3: Implementation Ready (4-6 hours)
1. `QUICKSTART.md` (set up environment)
2. `ARCHITECTURE.md` (understand design)
3. `docs/PROJECT_STRUCTURE.md` (code organization)
4. Add sample data
5. Test algorithms
6. Review API endpoints

### Path 4: Mobile Development (3-4 hours)
1. `README.md` (system overview)
2. `API_REFERENCE.md` (API contracts)
3. `docs/MOBILE_INTEGRATION.md` (Flutter examples)
4. `docs/SYSTEM_FLOW.md` (data flow)
5. Begin Flutter implementation

---

## 📞 Need Help?

### Document Structure Issues
- Check this index for correct file paths
- All documentation is in Markdown (.md)
- Use text editor or Markdown viewer

### Technical Questions
- Check `ARCHITECTURE.md` for design decisions
- Check `docs/ALGORITHMS.md` for algorithm details
- Check source code comments (heavily documented)

### API Questions
- `API_REFERENCE.md` has all endpoint specs
- Request/response examples included
- Error handling documented

### Mobile Integration Questions
- `docs/MOBILE_INTEGRATION.md` has Flutter examples
- Sync protocol explained step-by-step
- Hive cache structure defined

---

## ✅ Checklist: Have You Read...

### For Academic Review:
- [ ] `README.md`
- [ ] `DELIVERABLES.md`
- [ ] `ARCHITECTURE.md`
- [ ] `docs/ALGORITHMS.md`
- [ ] `docs/SYSTEM_FLOW.md`

### For Backend Development:
- [ ] `QUICKSTART.md`
- [ ] `ARCHITECTURE.md`
- [ ] `docs/PROJECT_STRUCTURE.md`
- [ ] `API_REFERENCE.md`
- [ ] Source code in `apps/`

### For Mobile Development:
- [ ] `README.md`
- [ ] `API_REFERENCE.md`
- [ ] `docs/MOBILE_INTEGRATION.md`
- [ ] `docs/SYSTEM_FLOW.md`

---

## 🎓 Educational Value

This documentation demonstrates:

✅ **Software Engineering Best Practices**
- Clear architecture documentation
- API-first design
- Mobile-first thinking
- Offline-first strategies

✅ **Machine Learning Integration**
- Naive Bayes classification
- Random Forest regression
- Feature engineering
- Model versioning

✅ **Algorithm Innovation**
- Modified Dijkstra (risk-weighted)
- Consensus scoring
- Multi-source validation

✅ **Mobile Development**
- Flutter integration patterns
- Efficient sync protocols
- Local caching strategies

✅ **Real-World Application**
- Disaster response system
- Community-driven data
- Government integration (MDRRMO)

---

**Index Version:** 1.0  
**Last Updated:** January 29, 2026  
**Total Documentation Files:** 9  
**Total Pages:** ~100 (if printed)  
**Status:** Complete & Ready for Review
