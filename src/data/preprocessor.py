import pandas as pd
import numpy as np
import datetime as dt

today = np.datetime64(dt.date.today())

def preprocess_rfq_data(df: pd.DataFrame, today=today) -> pd.DataFrame:
    df['Total_Requested_Volume'] = pd.to_numeric(df['Total_Requested_Volume'], errors='coerce')
    df = df[df['Total_Requested_Volume'] > 0]
    
    df['B_Price'] = pd.to_numeric(df['B_Price'], errors='coerce')
    df = df[df['B_Price'] > 0]
    
    df = df.drop(['Sales_Name','Sales_Initial','Tier','AssumedMaturity','YTWDate','Cusip','SpreadvsBenchmarkMid','GSpreadMid'], axis=1)
    
    col_clean = ['Country','Rating_SP','Coupon','Ccy','Country','Classification']
    df = df.dropna(subset=col_clean)
    df = df[pd.notna(df['Country']) & df['Country'].apply(lambda x: isinstance(x, str))]
    df = df[pd.notna(df['BloomIndustrySubGroup']) & df['BloomIndustrySubGroup'].apply(lambda x: isinstance(x, str))]
    
    df['Deal_Date'] = pd.to_datetime(df['Deal_Date'])
    df['Maturity'] = pd.to_datetime(df['Maturity'])
    df = df[df['Maturity']>today]
    
    df['dl_maturity_days'] = (df['Maturity'] - today).dt.days
    df['dl_maturity_months'] = df['dl_maturity_days']//30
    df['dl_maturity_years'] = round(df['dl_maturity_days']/365,2)
    
    bins = [0, 4, 10, float('inf')]  
    labels = ['short', 'mid', 'long']
    df['dl_m_category'] = pd.cut(df['dl_maturity_years'], bins=bins, labels=labels, right=False)
    df['Total_requested_Price*Amount'] = df['MidPrice'] * df['Total_Requested_Volume']
    
    return df

def get_unique_bonds(df):
    cols_re = ['Coupon']
    cols_ri = ['BloomIndustrySubGroup','Classification','Country','Ccy','Rating_SP','Maturity','dl_maturity_years','Type']
    
    rating_mapping = {
        'AAA': 21, 'Aaa': 21,
        'AA+': 20, 'Aa1': 20,
        'AA': 19, 'Aa2': 19,
        'AA-': 18, 'Aa3': 18,
        'A+': 17, 'A1': 17, '(P)A1':17,
        'A': 16, 'A2': 16,
        'A-': 15, 'A3': 15,
        'BBB+': 14, 'Baa1': 14, '(P)Baa1': 14,
        'BBB': 13, 'Baa2': 13,
        'BBB-': 12, 'Baa3': 12,
        'BB+': 11, 'Ba1': 11,
        'BB': 10, 'Ba2': 10,
        'BB-': 9, 'Ba3': 9,
        'B+': 8, 'B1': 8,
        'B': 7, 'B2': 7,
        'B-': 6, 'B3': 6,
        'CCC+': 5, 'Caa1': 5,
        'WR': 0,'CC':0, 'NR': 0
    }
    
    df_unique = df.drop_duplicates(subset='ISIN', keep='first')
    df_unique = df_unique[['ISIN']+cols_re+cols_ri]
    df_unique['Rating_SP_Ordinal'] = df_unique['Rating_SP'].map(rating_mapping)
    return df_unique