import pandas as pd
from datetime import timedelta

def resample_df(df, freq="5T"):
    if df.empty:
        return df
    df = df.copy()
    df = df.resample(freq).median().interpolate(limit=2)
    return df
