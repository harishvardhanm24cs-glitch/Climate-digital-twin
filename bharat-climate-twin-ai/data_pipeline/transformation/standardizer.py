import pandas as pd
import numpy as np

class ClimateDatasetStandardizer:
    """
    Reusable library of functions to format and sanitize weather datasets.
    """

    @staticmethod
    def standardize_dates(dates_series: pd.Series) -> pd.Series:
        """
        Converts any date representations into ISO-8601 date strings (YYYY-MM-DD).
        """
        return pd.to_datetime(dates_series, format='mixed', errors='coerce').dt.strftime('%Y-%m-%d')

    @staticmethod
    def standardize_coordinate_precision(coords_series: pd.Series, decimals: int = 4) -> pd.Series:
        """
        Rounds latitude/longitude coordinate series to a uniform float precision.
        """
        return coords_series.astype(float).round(decimals)

    @staticmethod
    def standardize_numeric_precision(values_series: pd.Series, decimals: int = 2) -> pd.Series:
        """
        Rounds climate measurement values (temperature, rainfall) to specified decimals.
        """
        # Ensure values are float, handles NaNs correctly
        return values_series.astype(float).round(decimals)

    @staticmethod
    def sanitize_temperature_sentinels(values_series: pd.Series, sentinel: float = 99.0) -> pd.Series:
        """
        Replaces IMD binary NoData sentinels (values >= sentinel, typically 99.9) with NaN.
        """
        # Return a series where values greater than or equal to the sentinel are replaced by NaN
        return pd.Series(np.where(values_series >= sentinel, np.nan, values_series))
