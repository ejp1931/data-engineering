import pandas as pd
from typing import List, Set, Tuple
import logging
'''
DATA CLEANER
used to clean data represented in memberInfo and memberPaidInfo
'''
class DataCleaner:

    '''
    Confirms the DataFrame has no duplicates over the column named col
    Args:
        df: DataFrame to validate
        col: the column to check for duplicates
    Return:
        cleaned DataFrame
    '''
    def __init__(self, logger: logging.Logger):
        self.logger = logger

    def clean_name_conflicts(self, df: pd.DataFrame, id_col: str, name_cols: List) -> pd.DataFrame:
        #list of duplicate values under col in the df
        df = df.copy()
        df['full_name'] = df[name_cols].astype(str).agg(" ".join, axis=1)
        duplicateIds = df[df.duplicated(id_col, keep=False)][id_col].unique().tolist()
        #if no duplicates
        
        if(len(duplicateIds) == 0):
            self.logger.info(f'No duplicates found in {id_col}')
            return df
        self.logger.warning(f'Duplicates found: \n{duplicateIds}')

        ids_to_remove = []
        #for all duplicates, if the names dont match remove both. If they do, keep the first
        for dupe_id in duplicateIds:
            id_rows = df[df[id_col] == dupe_id]
            unique_names = id_rows['full_name'].nunique()

            if(unique_names > 1):
                self.logger.warning(f'Name conflicts found for {id_col}:{dupe_id} - removing all entries')
                ids_to_remove.append(dupe_id)
            else:
                self.logger.warning(f'Duplicate {id_col} found for {dupe_id}')
                duplicates = id_rows.index[1:]
                df = df.drop(duplicates)
        #removing necessary ids
        if(len(ids_to_remove) > 0):
            df = df[~df[id_col].isin(ids_to_remove)]
            self.logger.info(f'Removed {len(ids_to_remove)} {id_col}s with name conflicts')
        
        df = df.drop('full_name', axis=1)

        return df


    '''
    Confirms a referencing value in mainDF exists in checkDF
    Args:
        mainDF: DataFrame holding referencing value
        checkDF: DataFrame being referenced
        col: name of the column we're checking
    Return:
        DataFrame with removed invalid fk references
    '''
    def clean_foreign_keys(self, mainDF: pd.DataFrame, checkDF: pd.DataFrame, col: str) -> pd.DataFrame:
        valid_keys = checkDF[col].unique()
        invalid_set = ~mainDF[col].isin(valid_keys)
        invalid_keys = mainDF[invalid_set][col].unique().tolist()

        if(len(invalid_keys) == 0):
            self.logger.info(f'All values of {col} valid')
            return mainDF
        else:
            self.logger.warning(f'{len(invalid_keys)} invalid entries found! Removing...')
            mainDF = mainDF[~invalid_set].copy()
            return mainDF


    '''
    Confirms that type of a column are as specified in the config
    Also confirms the necessary column exists
    Args:
        df: DataFrame holding table
        col: column name
        expected_type: type expected
    Return:
        pd.DataFrame: original dataframe with invalid rows removed
    '''
    def clean_data_types(self, df: pd.DataFrame, col: str, expected_type: type) -> pd.DataFrame:
        original_size = len(df)
        #TODO: move this to cleaning
        if(col not in df.columns):
            raise ValueError(f'Missing required column {col}')
        
        df = df.copy()

        if expected_type == int:
            #convert to int
            df[col] = pd.to_numeric(df[col], errors='coerce')
            df = df[df[col].notna()].copy()
            df[col] = df[col].astype(int)
        elif expected_type == float:
            #convert to float
            df[col] = pd.to_numeric(df[col], errors='coerce')
            df = df[df[col].notna()].copy()
            df[col] = df[col].astype(float)
        elif expected_type == str:
            #convert to string
            df[col] = df[col].astype(str)
        else:
            raise ValueError(f'Unsupported type {type}.')

        removed_count = original_size-len(df)
        if removed_count > 0:
            self.logger.info(f'Removed {removed_count} rows with invalid {col} values')

        return df
        
        
            