# 🧠 Bharat Climate Twin AI — AI Engine

The AI Engine manages the deep learning and machine learning models that power the predictive layer of the climate digital twin. It includes spatial-temporal monsoonal forecasting and regional weather anomaly predictions.

---

## 📂 Directory Layout

The ML pipelines are separated by pipeline steps:

```
ai-engine/
├── preprocessing/         # Raw data cleaning, spatial interpolation (NetCDF/HDF5), and grid aligning
├── training/              # Training scripts for neural networks & gradient boosting models
├── prediction/            # Live inference routines loaded by the FastAPI backend
├── models/                # PyTorch neural architecture definitions (Conv-LSTMs, LSTMs, CNNs)
├── evaluation/            # Model validation metrics, MSE, classification reports, and telemetry plots
└── weights/               # Serialized model weights (.pth, .json)
```

---

## 🔬 Modeling Framework

### 1. Monsoon Spatio-Temporal Prediction
*   **Architecture**: 3D Convolutional LSTM (Conv-LSTM) to capture both spatial landmass features and temporal monsoonal movements across the Indian subcontinent.
*   **Framework**: PyTorch.
*   **Input**: 50-year historical daily grids of IMD precipitation (0.25° x 0.25°) and temperature (0.5° x 0.5°), stacked with INSAT satellite thermal band frames.

### 2. Anomaly Hazard Classifier
*   **Architecture**: Extreme Gradient Boosting (XGBoost).
*   **Framework**: XGBoost.
*   **Output**: Multi-class classification of regional threat risks (heatwave, drought, flood surge).

---

## 🛠️ Data Preprocessing Pipeline

Geospatial files are preprocessed before ingestion:
1.  **Grid Alignment**: Converting irregular station data into a uniform mesh grid using Inverse Distance Weighting (IDW) interpolation.
2.  **Dimensionality Reduction**: Encoding 19-band INSAT sounder satellite profiles into lower latent vectors using a spatial autoencoder.
3.  **NetCDF Export**: Clean arrays are stored as `.nc` (NetCDF4) files in `data/processed/` for lightning-fast training data load.
