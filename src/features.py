import numpy as np
import pandas as pd

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate the great circle distance in kilometers between two points on the earth."""
    R = 6371  # Radius of the earth in km
    
    dlat = np.radians(lat2 - lat1)
    dlon = np.radians(lon2 - lon1)
    
    a = np.sin(dlat/2) * np.sin(dlat/2) + \
        np.cos(np.radians(lat1)) * np.cos(np.radians(lat2)) * \
        np.sin(dlon/2) * np.sin(dlon/2)
        
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))
    distance = R * c
    return distance

def calculate_rfm(orders_df):
    """Calculate Recency, Frequency, Monetary value given an orders dataframe."""
    orders_df['order_purchase_timestamp'] = pd.to_datetime(orders_df['order_purchase_timestamp'])
    max_date = orders_df['order_purchase_timestamp'].max()
    
    rfm = orders_df.groupby('customer_unique_id').agg({
        'order_purchase_timestamp': lambda x: (max_date - x.max()).days,
        'order_id': 'count',
        'order_value': 'sum'
    }).reset_index()
    
    rfm.rename(columns={
        'order_purchase_timestamp': 'Recency',
        'order_id': 'Frequency',
        'order_value': 'Monetary'
    }, inplace=True)
    
    return rfm

def build_model_features(orders_fact_df, geo_df):
    """
    Build features for the logistic regression model predicting late delivery.
    """
    pass
