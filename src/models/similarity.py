from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import pandas as pd

categorical_features = ['BloomIndustrySubGroup', 'Classification', 'Country', 'Ccy', 'Type']
numerical_features = ['Coupon', 'dl_maturity_years', 'Rating_SP_Ordinal']

class BondSimilarityEngine:
    def __init__(self):
        self.scaler = None
        self.one_hot_encoder = None
        self.similarity_matrix = None
        self.features = None
        self.isin_to_features = None
    
    def fit(self, df_unique):
        self.one_hot_encoder = OneHotEncoder()
        encoded_categorical = self.one_hot_encoder.fit_transform(df_unique[categorical_features])

        self.scaler = StandardScaler()
        scaled_numerical = self.scaler.fit_transform(df_unique[numerical_features])

        self.features = np.hstack((scaled_numerical, encoded_categorical.toarray()))
        self.similarity_matrix = cosine_similarity(self.features)
        
        self.isin_to_features = {isin: features for isin, features in zip(df_unique['ISIN'], self.features)}
        
        return self.similarity_matrix, self.scaler, self.one_hot_encoder, self.features
    
    def find_similar_bonds(self, bond_features, df_unique, n=10):
        similarity_scores = cosine_similarity(bond_features, self.features)
        top_indices = np.argsort(similarity_scores[0])[::-1][:n]
        return df_unique.iloc[top_indices]
    
    def get_bond_features(self, isin):
        return self.isin_to_features.get(isin)
    
    def transform_new_bond(self, bond_df):
        scaled_numerical = self.scaler.transform(bond_df[numerical_features])
        encoded_categorical = self.one_hot_encoder.transform(bond_df[categorical_features])
        return np.hstack((scaled_numerical, encoded_categorical.toarray()))