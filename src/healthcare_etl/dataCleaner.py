import pandas as pd
from typing import List, Set, Tuple
import logging
from .dataValidator import DataValidator
import numpy as np

'''
DATA CLEANER
used to clean data represented in memberInfo and memberPaidInfo
Easily expandable to other raw data files
'''
class DataCleaner:

    
    def __init__(self, logger: logging.Logger):
        self.logger = logger
        self.data_validator = DataValidator(self.logger)

    '''
    Confirms the DataFrame has no conflicts over the column named col
    Args:
        df: DataFrame to clean
        col: the column to check for duplicates
    Return:
        cleaned DataFrame
    '''
    def remove_col_conflicts(self, df1: pd.DataFrame, df2: pd.DataFrame, id_col: str, conflict_col: str, replace_nulls: bool) -> Tuple[pd.DataFrame, pd.DataFrame]:
        self.logger.info(f'Removing column conflicts of {conflict_col}...')
        #copy dfs so not in place
        df1 = df1.copy()
        df2 = df2.copy()
        #validate id_col and conflict_col for DataFrames
        try:
            #Validate for df1
            self.data_validator.validate_columns(df1, id_col)
            self.data_validator.validate_columns(df1, conflict_col)
            #Validate for df2
            self.data_validator.validate_columns(df2, id_col)
            self.data_validator.validate_columns(df2, conflict_col)
        except ValueError as e:
            self.logger.warning("Cannot find proper columns in df1 or df2, couldn't assess conflicts!")
            return df1, df2
        
        #check for conflicting entries
        if(replace_nulls):
            #replace nulls in df1 with entry from id_col in df2
            df2_value_map = df2.set_index(id_col)[conflict_col].dropna()
            df1[conflict_col] = df1[conflict_col].fillna(df1[id_col].map(df2_value_map.fillna('')))

            #replace nulls in df2 with entry from id_col in df1
            df1_value_map = df1.set_index(id_col)[conflict_col].dropna()
            df2[conflict_col] = df2[conflict_col].fillna(df2[id_col].map(df1_value_map.fillna('')))
        else:
            #drop null name entries
            df1 = df1.dropna(subset=[conflict_col])
            df2 = df2.dropna(subset=[conflict_col])

        #check for conflicts by id_col
        temp_merged_df = pd.merge(df1, df2, on=id_col, suffixes=['_df1', '_df2'])
        ids_to_drop = temp_merged_df[temp_merged_df[(conflict_col + '_df1')] != temp_merged_df[(conflict_col + '_df2')]][id_col]
        #dfs to return
        df1_cleaned = df1[~df1[id_col].isin(ids_to_drop)]  
        df2_cleaned = df2[~df2[id_col].isin(ids_to_drop)]

        return df1_cleaned, df2_cleaned

    '''
    Converts cols first_name_col and last_name_col to col with header full_name in df, returning df
    Args:
        df: Dataframe to add full_name col to
        first_name_col: the column to get the first name from
        last_name_col: the column to get the last name from
        full_name: the column header to store the full name under
    Return:
        DataFrame with full name
    '''
    def names_to_full(self, df: pd.DataFrame, first_name_col: str, last_name_col: str, full_name: str) -> pd.DataFrame:
        #Validate necessary columns exist:
        self.logger.info("Creating full name column...")
        try:
            self.data_validator.validate_columns(df, first_name_col)
            self.data_validator.validate_columns(df, last_name_col)
        except ValueError as e:
            self.logger.warning("Couldn't validate either first name column or last name column in df")
        #Add 'fullName' column to member_info:
        df[full_name] = df[first_name_col].fillna('').str.strip() + ' ' + df[last_name_col].fillna('').str.strip()
        df[full_name] = df[full_name].replace(' ', np.nan)
        #return df with a full name column
        return df
    
    '''
    Converts full_name column to first_name_col and last_name_col titled columns, seperating first and last name from full name
    Args:
        df: Dataframe to add first_name_col and last_name_col to
        first_name_col: the column to put first_name info into
        last_name_col: the column to put last_name info intor
        full_name: the column to retrieve full name from
    Return:
        DataFrame with first and last name columns
    '''
    def full_to_names(self, df: pd.DataFrame, first_name_col: str, last_name_col: str, full_name: str) -> pd.DataFrame:
        #Validate necessary columns exist:
        self.logger.info("Creating splitting up full_name column...")
        try:
            self.data_validator.validate_columns(df, full_name)
        except ValueError as e:
            self.logger.warning("Couldn't validate full_name col in df, returning original")
            return df
        
        #Add 'first_name_col' and 'last_name_col' columns to member_info:
        df[[first_name_col, last_name_col]] = df[full_name].str.split(' ', expand=True)
        #return df with a full name column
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
    #Still applicable for expansion although new csvs don't have the need.
    def clean_foreign_keys(self, mainDF: pd.DataFrame, checkDF: pd.DataFrame, col: str) -> pd.DataFrame:
        self.logger.info('Cleaning foreign key references...')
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
            #if the col is NaN then 'nan' will replace it which we don't want, replace with np.nan
            df[col] = df[col].replace('nan', np.nan)
        else:
            raise ValueError(f'Unsupported type {type}.')

        removed_count = original_size-len(df)
        if removed_count > 0:
            self.logger.info(f'Removed {removed_count} rows with invalid {col} values')

        return df
        
        
            