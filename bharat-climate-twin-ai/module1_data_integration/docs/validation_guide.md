# Phase 1.3 Validation System & Quality Gate Reference Guide

## 6-Layer QA Validation Gate Workflow

```
[Acquired Dataset Package]
            │
            ▼
+-------------------------------------------------------------+
| Layer 1: Integrity Validation                               |
|  - Cryptographic SHA256 Checksum Verification               |
|  - File Readability & Header Corruption Evaluation          |
+-------------------------------------------------------------+
            │
            ▼
+-------------------------------------------------------------+
| Layer 2: Structural Validation                              |
|  - Multidimensional Coordinate & Variable Array Presence    |
+-------------------------------------------------------------+
            │
            ▼
+-------------------------------------------------------------+
| Layer 3: Temporal Validation                                |
|  - Date Continuity, Chronological Ordering, & Leap Years    |
+-------------------------------------------------------------+
            │
            ▼
+-------------------------------------------------------------+
| Layer 4: Spatial Validation                                 |
|  - Lat (6.0°-38.5°N), Lon (68.0°-97.5°E), & Grid Alignment  |
+-------------------------------------------------------------+
            │
            ▼
+-------------------------------------------------------------+
| Layer 5: Climate Variable Validation                        |
|  - Non-Negative Rain Floor (0mm) & Temp Limits (-20°C..60°C) |
+-------------------------------------------------------------+
            │
            ▼
+-------------------------------------------------------------+
| Layer 6: Metadata Validation & QA Gate Score (%)            |
|  - Generates Multi-Format Reports under reports/            |
|  - PASS / FAIL Decision Gate                                |
+-------------------------------------------------------------+
```
