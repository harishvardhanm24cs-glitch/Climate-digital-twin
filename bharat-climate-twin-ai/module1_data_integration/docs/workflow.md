# Phase 1.2 Acquisition Workflow & Lifecycle Specifications

## Dataset Acquisition Lifecycle

```
[Official National Source File]
              │ (NetCDF, GRD, GeoTIFF, CSV, ZIP)
              ▼
+-------------------------------------------------------------+
| DatasetDetectorEngine                                       |
|  - Lazy Structural Header Inspection                         |
|  - Detects Variables, Dimensions (e.g. 365x129x135), & CRS   |
+-------------------------------------------------------------+
              │
              ▼
+-------------------------------------------------------------+
| DatasetChecksumEngine                                       |
|  - Cryptographic SHA256 Verification Hashing                |
+-------------------------------------------------------------+
              │
              ▼
+-------------------------------------------------------------+
| DatasetCatalogRegistry & ImportQueueManager                 |
|  - Registers Metadata (IMD Rainfall, Max Temp, Min Temp)    |
|  - Tracks Status (Completed, Waiting, Queued)               |
+-------------------------------------------------------------+
              │
              ▼
+-------------------------------------------------------------+
| DatasetPreviewEngine                                        |
|  - Generates Multidimensional Preview Grid Matrix           |
+-------------------------------------------------------------+
```

## Performance & Memory Management Rules
1. **Lazy Header Inspection**: File structure is evaluated using streaming header readers without loading multi-GB data tensors into RAM.
2. **Zero Ingestion Processing**: Data validation, database cleaning, coordinate re-projection, and PostgreSQL storage are deferred strictly to Phase 1.3/1.4.
