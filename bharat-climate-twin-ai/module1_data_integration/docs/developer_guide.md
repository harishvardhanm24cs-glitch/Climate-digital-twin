# Module 1 Developer Guide & API Reference

## Standalone Verification Execution

To verify Phase 1.2 Dataset Acquisition System:
```bash
py -m module1_data_integration.backend.acquisition.dataset_manager
```

Expected Output Sequence:
```
✓ IMD Rainfall Registered
✓ IMD Maximum Temperature Registered
✓ IMD Minimum Temperature Registered
✓ Dataset Metadata Generated
✓ Dataset Preview Generated
✓ Import Queue Ready
✓ National Climate Dataset Acquisition System Ready
```

## Running Unit & Integration Tests

```bash
py -m unittest discover module1_data_integration/tests
```
