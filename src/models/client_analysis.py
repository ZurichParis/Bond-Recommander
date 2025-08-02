import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

cols_key = ['ISIN',
            'BloomIndustrySector', 'BloomIndustrySubGroup',
            'Country','Ccy','Type',
            'Rating_SP',
            'Coupon', 'Frequency',
            'dl_maturity_years','dl_m_category'
           ]

class ClientAnalyzer:
    def __init__(self):
        self.client_appetite_hist = {}
        self.client_appetite_recent = {}
    
    def calculate_client_diversity(self, df):
        grouped = df.groupby('company_short_name').nunique()
        client_avg_diversity = {col: round(grouped[col].mean(),2) for col in cols_key}
        return client_avg_diversity
    
    def get_client_detail(self, client_name, df):
        grouped = df.groupby('company_short_name').nunique()
        client_diversity = {col: round(grouped.loc[client_name][col].mean(),2) for col in cols_key}
        return client_diversity
    
    def get_client_weighted_preference(self, client_name, df, preference):
        client_mask = df.company_short_name == client_name
        client_df = df[client_mask]
        weighted_sums = client_df.groupby(preference)['Total_requested_Price*Amount'].sum()
        return weighted_sums
    
    def calculate_client_appetite(self, client, df, isin_to_features, recent100=False):
        client_mask = df.company_short_name == client
        client_df = df[client_mask]
        if recent100:
            client_df = client_df.tail(100)
        
        weighted_sum = client_df.groupby('ISIN')['Total_requested_Price*Amount'].sum()
        overall_total = weighted_sum.sum()
        percentage = (weighted_sum / overall_total) * 100
        
        average_array_shape = next(iter(isin_to_features.values())).shape
        weighted_average_array = np.zeros(average_array_shape)
        
        for isin, weight in percentage.items():
            if isin in isin_to_features:
                weighted_average_array += isin_to_features[isin] * weight
        
        return weighted_average_array.reshape(1,-1)
    
    def build_client_appetite_profiles(self, df, isin_to_features):
        self.client_appetite_hist = {
            client: self.calculate_client_appetite(client, df, isin_to_features, recent100=False) 
            for client in df.company_short_name.unique()
        }
        
        self.client_appetite_recent = {
            client: self.calculate_client_appetite(client, df, isin_to_features, recent100=True) 
            for client in df.company_short_name.unique()
        }
        
        return self.client_appetite_hist, self.client_appetite_recent
    
    def recommend_clients_for_bond(self, bond_vector, client_appetite_dict, n=10):
        similarities = {}
        
        for client, client_vector in client_appetite_dict.items():
            similarity_score = cosine_similarity(bond_vector, client_vector)[0, 0]
            similarities[client] = similarity_score
        
        top_clients = sorted(similarities, key=similarities.get, reverse=True)[:n]
        return pd.DataFrame(top_clients, columns=['Client_Name'])