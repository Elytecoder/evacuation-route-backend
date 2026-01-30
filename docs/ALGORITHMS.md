# Algorithm Pseudocode - Evacuation Route Backend

This document contains detailed pseudocode for all core algorithms in the system.

---

## 1. Naive Bayes Validation Algorithm

### Purpose
Probabilistically validate crowdsourced hazard reports by comparing against baseline data and historical patterns.

### Mathematical Foundation

```
Bayes' Theorem:
P(Valid|Features) = [P(Features|Valid) × P(Valid)] / P(Features)

Where:
- P(Valid): Prior probability of a report being valid (learned from historical data)
- P(Features|Valid): Likelihood of observing these features given the report is valid
- P(Features): Evidence (normalizing constant)
- P(Valid|Features): Posterior probability (our output)
```

### Pseudocode

```python
FUNCTION validate_hazard_report(report):
    # STEP 1: Extract features from report
    features = EXTRACT_FEATURES(report)
    
    # STEP 2: Calculate individual feature probabilities
    P_proximity = CALCULATE_PROXIMITY_SCORE(report.location, baseline_hazards)
    P_historical = CALCULATE_HISTORICAL_FREQUENCY(report.location, report.type)
    P_plausibility = GET_TYPE_PLAUSIBILITY(report.type, report.location)
    P_temporal = CHECK_TEMPORAL_PATTERN(report.timestamp, report.type)
    
    # STEP 3: Naive assumption - features are independent
    # P(Features|Valid) = Product of individual feature probabilities
    likelihood = P_proximity × P_historical × P_plausibility × P_temporal
    
    # STEP 4: Apply Bayes' theorem
    prior_valid = 0.7  # 70% of reports are valid (learned from training)
    prior_invalid = 0.3
    
    # Calculate evidence P(Features)
    evidence = (likelihood × prior_valid) + ((1 - likelihood) × prior_invalid)
    
    # Calculate posterior
    posterior = (likelihood × prior_valid) / evidence
    
    # STEP 5: Determine confidence level
    variance = CALCULATE_VARIANCE([P_proximity, P_historical, P_plausibility, P_temporal])
    
    IF posterior >= 0.8 AND variance < 0.05:
        confidence = "HIGH"
    ELSE IF posterior >= 0.6 AND variance < 0.1:
        confidence = "MEDIUM"
    ELSE:
        confidence = "LOW"
    
    RETURN (posterior, confidence)

FUNCTION CALCULATE_PROXIMITY_SCORE(location, baseline_hazards):
    # Find nearest baseline hazard
    min_distance = INFINITY
    
    FOR EACH hazard IN baseline_hazards:
        distance = HAVERSINE_DISTANCE(location, hazard.location)
        IF distance < min_distance:
            min_distance = distance
    
    # Inverse exponential decay - closer = higher score
    score = 1.0 / (1 + min_distance_km)
    
    RETURN CLAMP(score, 0.0, 1.0)

FUNCTION CALCULATE_HISTORICAL_FREQUENCY(location, hazard_type):
    # Count approved reports of same type in 1km radius, last 12 months
    count = COUNT_HISTORICAL_REPORTS(location, hazard_type, radius=1km, months=12)
    
    # Logistic function - more reports = higher validity
    score = 1 / (1 + exp(-(count - 2)))
    
    RETURN score

FUNCTION GET_TYPE_PLAUSIBILITY(hazard_type, location):
    # Look up prior probability for this hazard type in this region
    # Would be learned from training data
    
    type_priors = {
        'flood_prone': 0.85,
        'cracked_road': 0.75,
        'impassable_road': 0.70,
        'falling_trees': 0.60,
        'manhole_hazard': 0.50,
        'landslide_risk': 0.65,
        'other': 0.40
    }
    
    RETURN type_priors.get(hazard_type, 0.5)

FUNCTION CHECK_TEMPORAL_PATTERN(timestamp, hazard_type):
    # Check if report timing matches expected patterns
    # E.g., flooding during monsoon season
    
    month = timestamp.month
    
    IF hazard_type == 'flood_prone' AND month IN [June, July, August, September]:
        RETURN 0.9  # Monsoon season - high plausibility
    ELSE IF hazard_type == 'falling_trees' AND month IN [May, November]:
        RETURN 0.8  # Typhoon season
    ELSE:
        RETURN 0.7  # Neutral
```

---

## 2. Consensus Scoring Algorithm

### Purpose
Aggregate multiple crowdsourced reports for the same hazard to increase confidence.

### Pseudocode

```python
FUNCTION calculate_consensus(target_report):
    # STEP 1: Find spatially and temporally clustered reports
    SPATIAL_RADIUS = 50  # meters
    TEMPORAL_WINDOW = 48  # hours
    
    clustered_reports = FIND_NEARBY_REPORTS(
        target_report.location,
        target_report.hazard_type,
        radius=SPATIAL_RADIUS,
        time_window=TEMPORAL_WINDOW
    )
    
    IF LENGTH(clustered_reports) == 0:
        RETURN (0.0, "LOW")
    
    # STEP 2: Calculate weighted components
    naive_bayes_weight = AVERAGE([r.naive_bayes_score FOR r IN clustered_reports])
    
    temporal_weight = CALCULATE_TEMPORAL_CLUSTERING(clustered_reports)
    spatial_weight = CALCULATE_SPATIAL_CLUSTERING(clustered_reports)
    diversity_weight = CALCULATE_REPORTER_DIVERSITY(clustered_reports)
    
    # STEP 3: Weighted average
    weights = {
        'naive_bayes': 0.4,
        'temporal': 0.2,
        'spatial': 0.2,
        'diversity': 0.2
    }
    
    consensus_score = (
        naive_bayes_weight × weights['naive_bayes'] +
        temporal_weight × weights['temporal'] +
        spatial_weight × weights['spatial'] +
        diversity_weight × weights['diversity']
    )
    
    # STEP 4: Apply diversity bonus
    consensus_score = MIN(consensus_score × (1 + diversity_weight × 0.2), 1.0)
    
    # STEP 5: Classify risk
    IF consensus_score < 0.4:
        risk_level = "LOW"
    ELSE IF consensus_score < 0.7:
        risk_level = "MEDIUM"
    ELSE:
        risk_level = "HIGH"
    
    RETURN (consensus_score, risk_level)

FUNCTION CALCULATE_TEMPORAL_CLUSTERING(reports):
    # Tighter time span = higher weight
    
    IF LENGTH(reports) == 1:
        RETURN 1.0
    
    timestamps = [r.reported_at FOR r IN reports]
    time_span_hours = (MAX(timestamps) - MIN(timestamps)).total_hours
    
    # Linear decay over temporal window
    weight = 1.0 - (time_span_hours / TEMPORAL_WINDOW)
    
    RETURN CLAMP(weight, 0.0, 1.0)

FUNCTION CALCULATE_SPATIAL_CLUSTERING(reports):
    # Tighter cluster = higher weight
    
    IF LENGTH(reports) == 1:
        RETURN 1.0
    
    # Calculate centroid
    centroid_lat = AVERAGE([r.latitude FOR r IN reports])
    centroid_lng = AVERAGE([r.longitude FOR r IN reports])
    
    # Calculate average distance from centroid
    distances = []
    FOR EACH report IN reports:
        distance = HAVERSINE_DISTANCE(
            (report.latitude, report.longitude),
            (centroid_lat, centroid_lng)
        )
        APPEND distance TO distances
    
    avg_distance = AVERAGE(distances)
    
    # Normalize: tighter cluster = higher weight
    weight = 1.0 - (avg_distance / SPATIAL_RADIUS)
    
    RETURN CLAMP(weight, 0.0, 1.0)

FUNCTION CALCULATE_REPORTER_DIVERSITY(reports):
    # Different devices = higher confidence (not spam)
    
    unique_devices = COUNT_UNIQUE([r.device_id FOR r IN reports])
    
    # Cap at 5 reporters for max weight
    diversity = MIN(unique_devices / 5.0, 1.0)
    
    RETURN diversity
```

---

## 3. Random Forest Risk Prediction

### Purpose
Predict road segment risk using ensemble of decision trees.

### Pseudocode

```python
FUNCTION train_random_forest_model(training_data):
    # STEP 1: Load features and labels
    X = []  # Features matrix
    y = []  # Labels vector
    
    FOR EACH record IN training_data:
        features = EXTRACT_ROAD_FEATURES(record)
        X.APPEND(features)
        y.APPEND(record.actual_risk_score)
    
    # STEP 2: Preprocessing
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # STEP 3: Train/test split
    X_train, X_test, y_train, y_test = TRAIN_TEST_SPLIT(
        X_scaled, y, 
        test_size=0.2, 
        random_state=42
    )
    
    # STEP 4: Train Random Forest
    model = RandomForestRegressor(
        n_estimators=100,        # 100 trees
        max_depth=15,            # Limit tree depth
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42
    )
    
    model.fit(X_train, y_train)
    
    # STEP 5: Evaluate
    y_pred = model.predict(X_test)
    rmse = SQRT(MEAN((y_test - y_pred)^2))
    mae = MEAN(ABS(y_test - y_pred))
    r2 = R2_SCORE(y_test, y_pred)
    
    PRINT("RMSE:", rmse)
    PRINT("MAE:", mae)
    PRINT("R²:", r2)
    
    # STEP 6: Save model
    SAVE_PICKLE(model, "ml_models/random_forest/model_v1.0.pkl")
    SAVE_PICKLE(scaler, "ml_models/random_forest/scaler_v1.0.pkl")
    
    RETURN model

FUNCTION predict_road_risk(segment):
    # Load trained model
    model = LOAD_PICKLE("ml_models/random_forest/model_v1.0.pkl")
    scaler = LOAD_PICKLE("ml_models/random_forest/scaler_v1.0.pkl")
    
    # Extract features
    features = EXTRACT_ROAD_FEATURES(segment)
    
    # Scale features
    features_scaled = scaler.transform([features])
    
    # Predict
    risk_score = model.predict(features_scaled)[0]
    
    # Ensure valid range
    risk_score = CLAMP(risk_score, 0.0, 1.0)
    
    RETURN risk_score

FUNCTION EXTRACT_ROAD_FEATURES(segment):
    # Feature vector (15 features)
    features = [
        COUNT_NEARBY_HAZARDS(segment, radius=50m),
        AVERAGE_HAZARD_SEVERITY(segment),
        ENCODE_ROAD_TYPE(segment.road_type),
        segment.road_width_meters,
        ENCODE_PAVEMENT_CONDITION(segment.pavement_condition),
        1 IF segment.has_drainage ELSE 0,
        GET_ELEVATION(segment.location),
        GET_SLOPE(segment.location),
        DISTANCE_TO_WATERWAY(segment.location),
        ENCODE_TREE_DENSITY(segment.location),
        COUNT_HISTORICAL_INCIDENTS(segment),
        GET_AVERAGE_RAINFALL(segment.location),
        1 IF HAS_FLOOD_HISTORY(segment) ELSE 0,
        ENCODE_TRAFFIC_VOLUME(segment),
        DAYS_SINCE_MAINTENANCE(segment)
    ]
    
    RETURN features
```

---

## 4. Modified Dijkstra Algorithm

### Purpose
Find SAFEST path (not shortest) using risk-weighted graph.

### Key Modification
```
Edge Weight = (risk_score^2 × 100) + (distance_meters × 0.01)

Risk dominates the weight calculation.
Distance is secondary tiebreaker.
```

### Pseudocode

```python
FUNCTION find_safest_path(graph, start_node, end_node, max_risk_threshold):
    # Priority queue: (cumulative_weight, cumulative_risk, cumulative_distance, node, path)
    priority_queue = [(0, 0, 0, start_node, [start_node])]
    
    visited = SET()
    best_risk = {start_node: 0}  # Track best risk to each node
    
    iterations = 0
    MAX_ITERATIONS = 10000
    
    WHILE priority_queue IS NOT EMPTY AND iterations < MAX_ITERATIONS:
        iterations += 1
        
        # Pop node with lowest weight
        (cum_weight, cum_risk, cum_dist, current, path) = POP_MIN(priority_queue)
        
        # Found destination
        IF current == end_node:
            RETURN (path, cum_risk, cum_dist)
        
        # Skip if already visited
        IF current IN visited:
            CONTINUE
        
        ADD current TO visited
        
        # Explore neighbors
        FOR EACH edge IN graph[current]:
            neighbor = edge.end_node
            
            IF neighbor IN visited:
                CONTINUE
            
            # Calculate new cumulative values
            new_risk = cum_risk + edge.risk_score
            new_dist = cum_dist + edge.distance
            
            # Prune dangerous paths
            IF new_risk > max_risk_threshold:
                CONTINUE
            
            # Calculate edge weight (THE KEY MODIFICATION)
            edge_weight = CALCULATE_EDGE_WEIGHT(edge.risk_score, edge.distance)
            new_weight = cum_weight + edge_weight
            
            # Only add if this is a safer path to neighbor
            IF neighbor NOT IN best_risk OR new_risk < best_risk[neighbor]:
                best_risk[neighbor] = new_risk
                new_path = path + [neighbor]
                
                PUSH priority_queue, (new_weight, new_risk, new_dist, neighbor, new_path)
    
    # No path found
    RETURN (NULL, INFINITY, INFINITY)

FUNCTION CALCULATE_EDGE_WEIGHT(risk_score, distance_meters):
    """
    Risk-dominant weight function.
    
    Examples:
        Low risk (0.1), 1000m:   weight = (0.1^2 × 100) + (1000 × 0.01) = 1 + 10 = 11
        High risk (0.8), 500m:   weight = (0.8^2 × 100) + (500 × 0.01) = 64 + 5 = 69
        
    Algorithm prefers longer, safer route.
    """
    
    risk_penalty = (risk_score ^ 2) × 100
    distance_penalty = distance_meters × 0.01
    
    weight = risk_penalty + distance_penalty
    
    RETURN weight

FUNCTION BUILD_GRAPH(road_segments):
    """
    Build adjacency list from road segments.
    """
    graph = DICTIONARY()
    
    FOR EACH segment IN road_segments:
        start = segment.start_node_id
        end = segment.end_node_id
        
        # Add forward edge
        IF start NOT IN graph:
            graph[start] = []
        
        APPEND {
            'end_node': end,
            'risk_score': segment.dynamic_risk_score,
            'distance': segment.length_meters,
            'road_name': segment.road_name
        } TO graph[start]
        
        # Add reverse edge if bidirectional
        IF segment.bidirectional:
            IF end NOT IN graph:
                graph[end] = []
            
            APPEND {
                'end_node': start,
                'risk_score': segment.dynamic_risk_score,
                'distance': segment.length_meters,
                'road_name': segment.road_name
            } TO graph[end]
    
    RETURN graph
```

---

## 5. Route Enrichment

### Purpose
Add hazard warnings and evacuation center info to calculated route.

### Pseudocode

```python
FUNCTION enrich_route(path, segments):
    # Find hazards along route
    hazards = []
    
    FOR EACH segment IN segments:
        nearby_hazards = QUERY_HAZARDS_WITHIN_RADIUS(segment.location, 50m)
        
        FOR EACH hazard IN nearby_hazards:
            APPEND {
                'type': hazard.hazard_type,
                'severity': hazard.severity,
                'location': hazard.location,
                'description': hazard.description,
                'distance_from_route': CALCULATE_DISTANCE(segment, hazard)
            } TO hazards
    
    # Find evacuation centers near destination
    last_segment = segments[LENGTH(segments) - 1]
    evacuation_centers = QUERY_EVACUATION_CENTERS_WITHIN_RADIUS(
        last_segment.end_location, 
        200m
    )
    
    # Calculate summary
    total_distance = SUM([s.distance FOR s IN segments])
    total_risk = SUM([s.risk_score FOR s IN segments])
    avg_risk = total_risk / LENGTH(segments)
    estimated_time = (total_distance / 1000) / 30 × 60  # 30 km/h, convert to minutes
    
    enriched_route = {
        'path': path,
        'segments': segments,
        'summary': {
            'total_distance_km': total_distance / 1000,
            'total_risk_score': total_risk,
            'average_risk': avg_risk,
            'estimated_time_minutes': estimated_time,
            'num_segments': LENGTH(segments)
        },
        'hazards_along_route': hazards,
        'evacuation_centers_nearby': evacuation_centers
    }
    
    RETURN enriched_route
```

---

## 6. Mobile Delta Sync

### Purpose
Efficiently sync only changed data to mobile devices.

### Pseudocode

```python
FUNCTION delta_sync(device_id, client_baseline_version, client_roads_version):
    # Get current server versions
    server_baseline_version = GET_LATEST_VERSION('baseline_hazards')
    server_roads_version = GET_LATEST_VERSION('road_segments')
    
    # Check if updates available
    IF client_baseline_version >= server_baseline_version AND 
       client_roads_version >= server_roads_version:
        RETURN {
            'has_updates': FALSE,
            'message': 'Client is up to date'
        }
    
    # Get updated records
    updated_hazards = []
    IF client_baseline_version < server_baseline_version:
        updated_hazards = QUERY(
            baseline_hazards 
            WHERE version > client_baseline_version
        )
    
    updated_segments = []
    IF client_roads_version < server_roads_version:
        updated_segments = QUERY(
            road_segments 
            WHERE version > client_roads_version
        )
    
    # Build response
    response = {
        'has_updates': TRUE,
        'versions': {
            'baseline_hazards': {
                'current': server_baseline_version,
                'client': client_baseline_version,
                'updates_count': LENGTH(updated_hazards)
            },
            'road_segments': {
                'current': server_roads_version,
                'client': client_roads_version,
                'updates_count': LENGTH(updated_segments)
            }
        },
        'data': {
            'baseline_hazards': SERIALIZE(updated_hazards),
            'road_segments': SERIALIZE(updated_segments)
        },
        'checksum': CALCULATE_SHA256(response.data)
    }
    
    # Update device sync metadata
    UPDATE_SYNC_METADATA(
        device_id,
        server_baseline_version,
        server_roads_version
    )
    
    RETURN response
```

---

**Document Version:** 1.0  
**Last Updated:** January 29, 2026  
**Status:** Prototype 1 Algorithm Definitions
