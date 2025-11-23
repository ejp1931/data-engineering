import pandas as pd
from typing import List, Set, Tuple

import logging
#Validates input quality and desired schemas
class DataValidator:
    #Initialize DataValitator with shared logger
    def __init__(self, logger: logging.Logger):
        self.logger = logger

    '''
    Confirms df contains necessary column
    Args:
        df: DataFrame holding table
        col: column name
    Return:
        pd.DataFrame: original dataframe with invalid rows removed
    '''
    def validate_columns(self, df: pd.DataFrame, col: str) -> None:
        if not col in df.columns:
            raise ValueError(f'Missing required column {col}')
        
            