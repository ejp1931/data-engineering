import pandas as pd
from typing import List, Set, Tuple
#Validates input quality and desired schemas
class DataValidator:
    '''
    Confirms df contains necessary column
    Args:
        df: DataFrame holding table
        col: column name
    Return:
        pd.DataFrame: original dataframe with invalid rows removed
    '''
    @staticmethod
    def validate_columns(df: pd.DataFrame, col: str) -> None:
        print('Columns: ', df.columns)
        if not col in df.columns:
            raise ValueError(f'Missing required column {col}')
        
        
            