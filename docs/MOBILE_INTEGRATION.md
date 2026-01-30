# Mobile Integration Guide - Flutter to Django Backend

This document explains how the Flutter mobile app will integrate with this Django backend.

---

## 📱 Mobile App Architecture

### Technology Stack
- **Framework**: Flutter (Dart)
- **Local Cache**: Hive or SQLite
- **HTTP Client**: Dio or http package
- **Map Rendering**: Mapbox Flutter SDK or Google Maps Flutter
- **State Management**: Provider/Riverpod

---

## 🔄 Integration Flow

### 1. Initial App Launch (First Time)

```dart
// Flutter pseudocode
Future<void> initializeApp() async {
  // Step 1: Check if local cache exists
  bool hasCachedData = await CacheService.hasData();
  
  if (!hasCachedData) {
    // Step 2: Perform bootstrap sync
    await performBootstrapSync();
  }
  
  // Step 3: Build local routing graph
  await GraphBuilder.buildFromCache();
  
  // Step 4: Navigate to home screen
  Navigator.pushReplacementNamed(context, '/home');
}

Future<void> performBootstrapSync() async {
  // Call Django backend
  final response = await dio.get(
    'https://api.evacuation-route.ph/v1/sync/bootstrap/',
    options: Options(
      headers: {
        'X-Device-ID': await DeviceInfo.getDeviceId(),
        'X-App-Version': '1.0.0',
        'X-OS-Version': Platform.operatingSystemVersion,
      }
    )
  );
  
  // Step 1: Save baseline hazards to Hive
  final baselineHazards = response.data['data']['baseline_hazards'];
  for (var hazard in baselineHazards) {
    await HiveService.saveBaselineHazard(hazard);
  }
  
  // Step 2: Save road segments to Hive
  final roadSegments = response.data['data']['road_segments'];
  for (var segment in roadSegments) {
    await HiveService.saveRoadSegment(segment);
  }
  
  // Step 3: Save sync metadata
  await HiveService.saveSyncMetadata({
    'baseline_version': response.data['versions']['baseline_hazards'],
    'roads_version': response.data['versions']['road_segments'],
    'last_sync': DateTime.now().toIso8601String(),
  });
  
  print('Bootstrap sync complete: ${baselineHazards.length} hazards cached');
}
```

---

### 2. Hazard Reporting Flow

```dart
// User long-presses on map
void onMapLongPress(LatLng location) {
  showDialog(
    context: context,
    builder: (context) => HazardReportDialog(location: location),
  );
}

class HazardReportDialog extends StatefulWidget {
  final LatLng location;
  
  // User fills out:
  // - Hazard type (dropdown)
  // - Description (text field)
  // - Optional photo (camera/gallery)
}

Future<void> submitHazardReport(HazardReport report) async {
  // Check internet connectivity
  bool isOnline = await ConnectivityService.isConnected();
  
  if (isOnline) {
    // Submit immediately
    try {
      final response = await dio.post(
        'https://api.evacuation-route.ph/v1/hazards/report/',
        data: {
          'device_id': await DeviceInfo.getDeviceId(),
          'hazard_type': report.hazardType,
          'latitude': report.latitude,
          'longitude': report.longitude,
          'description': report.description,
          'reported_at': report.timestamp.toIso8601String(),
          'has_photo': report.hasPhoto,
          'has_video': false,
          'media_references': report.mediaReferences,
        }
      );
      
      // Show success message
      showSnackBar('Report submitted! Validation score: ${response.data['validation']['naive_bayes_score']}');
      
    } catch (e) {
      // Network error - queue for later
      await queueReportForSync(report);
      showSnackBar('Report queued (offline). Will sync when online.');
    }
    
  } else {
    // Offline - queue report
    await queueReportForSync(report);
    showSnackBar('Report saved locally. Will sync when online.');
  }
}

Future<void> queueReportForSync(HazardReport report) async {
  // Save to local queue (Hive box)
  final queueBox = await Hive.openBox<HazardReport>('pending_reports');
  await queueBox.add(report);
}

// Background sync service
class BackgroundSyncService {
  static Future<void> syncPendingReports() async {
    final queueBox = await Hive.openBox<HazardReport>('pending_reports');
    
    if (queueBox.isEmpty) return;
    
    bool isOnline = await ConnectivityService.isConnected();
    if (!isOnline) return;
    
    // Submit all queued reports
    for (var i = 0; i < queueBox.length; i++) {
      final report = queueBox.getAt(i);
      
      try {
        await submitHazardReport(report);
        await queueBox.deleteAt(i);  // Remove from queue
      } catch (e) {
        print('Failed to sync report $i: $e');
        // Keep in queue, retry later
      }
    }
  }
}
```

---

### 3. Route Calculation

```dart
Future<RouteResult> calculateSafestRoute(LatLng start, LatLng destination) async {
  // Option A: Server-side calculation (recommended for Prototype 1)
  try {
    final response = await dio.post(
      'https://api.evacuation-route.ph/v1/routing/calculate/',
      data: {
        'start_latitude': start.latitude,
        'start_longitude': start.longitude,
        'end_latitude': destination.latitude,
        'end_longitude': destination.longitude,
        'prefer_evacuation_centers': true,
        'max_risk_threshold': 0.6,
      }
    );
    
    return RouteResult.fromJson(response.data);
    
  } catch (e) {
    // Fallback: Use cached data for offline routing
    return calculateRouteOffline(start, destination);
  }
}

Future<RouteResult> calculateRouteOffline(LatLng start, LatLng destination) async {
  // Option B: Client-side Dijkstra (future enhancement)
  
  // Step 1: Load road network from Hive
  final graphBox = await Hive.openBox('road_graph');
  final graph = graphBox.get('graph_data');
  
  // Step 2: Run Modified Dijkstra on device
  final dijkstra = ModifiedDijkstraFlutter(graph);
  final path = await dijkstra.findSafestPath(start, destination);
  
  return RouteResult(
    status: 'SUCCESS',
    path: path,
    totalRisk: path.totalRisk,
    totalDistance: path.totalDistance,
  );
}

// Display route on map
void displayRoute(RouteResult route) {
  // Clear previous route
  mapController.clearPolylines();
  
  // Draw route polyline
  final polyline = Polyline(
    polylineId: PolylineId('safest_route'),
    points: route.waypoints.map((wp) => LatLng(wp.lat, wp.lng)).toList(),
    color: Colors.blue,
    width: 5,
  );
  
  mapController.addPolyline(polyline);
  
  // Add hazard markers along route
  for (var hazard in route.hazardsAlongRoute) {
    mapController.addMarker(
      Marker(
        markerId: MarkerId(hazard.id),
        position: LatLng(hazard.latitude, hazard.longitude),
        icon: getHazardIcon(hazard.type, hazard.severity),
        infoWindow: InfoWindow(
          title: hazard.type,
          snippet: hazard.description,
        ),
      ),
    );
  }
  
  // Show route summary
  showBottomSheet(
    context: context,
    builder: (context) => RouteSummarySheet(route: route),
  );
}
```

---

### 4. Periodic Delta Sync

```dart
// Background service (using WorkManager or similar)
class PeriodicSyncService {
  static const Duration syncInterval = Duration(hours: 6);
  
  static Future<void> performDeltaSync() async {
    // Step 1: Check connectivity
    bool isOnline = await ConnectivityService.isConnected();
    if (!isOnline) return;
    
    // Step 2: Check if on WiFi (optional - save mobile data)
    bool isWiFi = await ConnectivityService.isWiFi();
    if (!isWiFi) {
      // Only sync on WiFi (user preference)
      return;
    }
    
    // Step 3: Get current versions from cache
    final metadata = await HiveService.getSyncMetadata();
    final baselineVersion = metadata['baseline_version'] ?? 0;
    final roadsVersion = metadata['roads_version'] ?? 0;
    
    // Step 4: Request delta updates
    try {
      final response = await dio.get(
        'https://api.evacuation-route.ph/v1/sync/delta/',
        queryParameters: {
          'baseline_version': baselineVersion,
          'roads_version': roadsVersion,
        },
        options: Options(
          headers: {
            'X-Device-ID': await DeviceInfo.getDeviceId(),
          }
        )
      );
      
      if (response.statusCode == 304) {
        // No updates available
        print('Already up to date');
        return;
      }
      
      // Step 5: Apply updates to cache
      final updates = response.data['data'];
      
      // Update baseline hazards
      for (var hazard in updates['baseline_hazards']) {
        await HiveService.upsertBaselineHazard(hazard);
      }
      
      // Update road segments
      for (var segment in updates['road_segments']) {
        await HiveService.upsertRoadSegment(segment);
      }
      
      // Step 6: Update sync metadata
      await HiveService.saveSyncMetadata({
        'baseline_version': response.data['versions']['baseline_hazards']['current'],
        'roads_version': response.data['versions']['road_segments']['current'],
        'last_sync': DateTime.now().toIso8601String(),
      });
      
      // Step 7: Rebuild routing graph
      await GraphBuilder.rebuildGraph();
      
      print('Delta sync complete: ${updates['baseline_hazards'].length} hazards updated');
      
    } catch (e) {
      print('Delta sync failed: $e');
    }
  }
}

// Register periodic sync (in main.dart)
void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  
  // Initialize Hive
  await Hive.initFlutter();
  
  // Register background sync
  await Workmanager().initialize(callbackDispatcher);
  await Workmanager().registerPeriodicTask(
    'delta-sync',
    'periodicDeltaSync',
    frequency: Duration(hours: 6),
    constraints: Constraints(
      networkType: NetworkType.connected,
    ),
  );
  
  runApp(EvacuationRouteApp());
}

void callbackDispatcher() {
  Workmanager().executeTask((task, inputData) async {
    if (task == 'periodicDeltaSync') {
      await PeriodicSyncService.performDeltaSync();
      await BackgroundSyncService.syncPendingReports();
    }
    return Future.value(true);
  });
}
```

---

## 🗄️ Local Cache Structure (Hive)

### Hive Boxes

```dart
// Box 1: Baseline Hazards
class BaselineHazardCache {
  String id;
  String hazardType;
  double latitude;
  double longitude;
  String severity;
  String description;
  int version;
}

// Box 2: Road Segments
class RoadSegmentCache {
  String id;
  String startNodeId;
  String endNodeId;
  double startLat;
  double startLng;
  double endLat;
  double endLng;
  String roadName;
  double riskScore;
  double distanceMeters;
  int version;
}

// Box 3: Pending Reports Queue
class PendingReportCache {
  String tempId;
  String hazardType;
  double latitude;
  double longitude;
  String description;
  String timestamp;
  bool hasPhoto;
  List<String> mediaReferences;
}

// Box 4: Sync Metadata
class SyncMetadataCache {
  int baselineVersion;
  int roadsVersion;
  String lastSyncTimestamp;
  String deviceId;
}
```

---

## 📊 Storage Estimates

### Initial Bootstrap Download
```
1000 baseline hazards × ~100 bytes = 100 KB
5000 road segments × ~200 bytes = 1 MB
Total: ~1-2 MB compressed
```

### Delta Updates (per sync)
```
Typical: 10-50 hazards × 100 bytes = 1-5 KB
Large update: 100 hazards + 200 segments = ~50 KB
```

### Local Storage Usage
```
Hive database: 2-5 MB
Cached images: 10-50 MB (if enabled)
Total: ~15-55 MB
```

---

## 🔐 Offline-First Capabilities

### What Works Offline
✅ View cached hazard map  
✅ Submit hazard reports (queued)  
✅ Calculate routes (using cached data)  
✅ View route history  
✅ Browse evacuation centers  

### What Requires Internet
❌ Initial bootstrap sync  
❌ Real-time hazard updates  
❌ MDRRMO approval status  
❌ Server-side route calculation  
❌ Photo/video uploads  

---

## 🚀 Performance Optimizations

### 1. Lazy Loading
```dart
// Only load road segments for visible map region
Future<void> loadRoadSegmentsForRegion(LatLngBounds bounds) async {
  final segments = await HiveService.getSegmentsInBounds(
    bounds.southwest,
    bounds.northeast,
  );
  
  // Load only necessary data
}
```

### 2. Pagination
```dart
// Load hazards in batches
Future<List<Hazard>> loadHazardsPage(int page, int pageSize) async {
  final offset = page * pageSize;
  return await HiveService.getHazards(offset: offset, limit: pageSize);
}
```

### 3. Background Sync Strategy
```dart
// Exponential backoff for sync retries
int retryCount = 0;
int backoffDelaySeconds = 2;

while (retryCount < 5) {
  try {
    await performDeltaSync();
    break;  // Success
  } catch (e) {
    retryCount++;
    backoffDelaySeconds *= 2;  // 2, 4, 8, 16, 32 seconds
    await Future.delayed(Duration(seconds: backoffDelaySeconds));
  }
}
```

---

## 🔔 Push Notifications (Future)

### Critical Updates
When MDRRMO approves high-severity hazards:
```dart
// Backend sends push notification
FCM.send({
  'to': device_tokens,
  'notification': {
    'title': 'Critical Hazard Alert',
    'body': 'Flood reported on Rizal Street - avoid area',
  },
  'data': {
    'hazard_id': '550e8400-e29b-41d4-a716-446655440099',
    'sync_required': true,
  }
});

// Flutter receives and syncs
FirebaseMessaging.onMessage.listen((RemoteMessage message) {
  if (message.data['sync_required'] == true) {
    performDeltaSync();
  }
  
  showLocalNotification(message);
});
```

---

**Document Version:** 1.0  
**Last Updated:** January 29, 2026  
**Status:** Prototype 1 Mobile Integration Guide
