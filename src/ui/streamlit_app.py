import streamlit as st
import pandas as pd
import numpy as np
from src.data.loader import load_data
from src.data.preprocessor import preprocess_rfq_data, get_unique_bonds
from src.models.similarity import BondSimilarityEngine
from src.models.client_analysis import ClientAnalyzer
from src.utils.bond_utils import create_new_bond_dataframe, is_existing_bond

FILE_PATH = "RFQ_Data_Challenge_HEC_Mock.csv"

@st.cache(allow_output_mutation=True)
def load_and_preprocess_data(file_path):
    df = load_data(file_path)
    df = preprocess_rfq_data(df)
    return df

@st.cache(allow_output_mutation=True)
def calculate_similarity_and_profiles(df):
    df_unique = get_unique_bonds(df)
    
    similarity_engine = BondSimilarityEngine()
    similarity_matrix, scaler, one_hot_encoder, features = similarity_engine.fit(df_unique)
    
    st.session_state.similarity_engine = similarity_engine
    
    client_analyzer = ClientAnalyzer()
    client_appetite_hist, client_appetite_recent = client_analyzer.build_client_appetite_profiles(
        df, similarity_engine.isin_to_features
    )
    
    return df_unique, similarity_engine, client_analyzer, client_appetite_hist, client_appetite_recent

def main():
    st.title('Natixis Bond Recommender')
    
    data_load_state = st.text('Loading data...')
    df = load_and_preprocess_data(FILE_PATH)
    data_load_state.text("Done with loading")
    
    df_unique, similarity_engine, client_analyzer, client_appetite_hist, client_appetite_recent = calculate_similarity_and_profiles(df)
    
    st.subheader('Existing ISIN')
    query = st.text_input('Enter existing ISIN for query: (i.e. XS1985806600)')
    
    if query:
        if is_existing_bond(query, df_unique):
            bond_features = similarity_engine.get_bond_features(query).reshape(1,-1)
            
            client_hist_recommendations = client_analyzer.recommend_clients_for_bond(
                bond_features, client_appetite_hist, n=10
            )
            client_recent_recommendations = client_analyzer.recommend_clients_for_bond(
                bond_features, client_appetite_recent, n=10
            )
            bond_recommendations = similarity_engine.find_similar_bonds(
                bond_features, df_unique, n=10
            )
            
            if st.checkbox('Show similar bonds'):
                st.subheader('Queried bond')
                st.write(df_unique[df_unique['ISIN']==query])
                st.subheader('Similar bonds')
                st.write(bond_recommendations)
            
            if st.checkbox('Show potential clients'):
                st.subheader('According to client recent deals')
                st.write(client_recent_recommendations)
                st.subheader('According to client historical deals')
                st.write(client_hist_recommendations)
        else:
            st.error(f"ISIN {query} not found in the dataset")

if __name__ == "__main__":
    main()