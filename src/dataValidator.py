import pandas as pd
from typing import List, Set, Tuple
#Validates input quality and desired schemas
class DataValidator:

    '''
    Confirms the DataFrame has no duplicates over the column named col
    Args:
        df: DataFrame to validate
        col: the column to check for duplicates
    Return:
        Tuple[
            bool: True if has duplicates, False if not
            List: List of values that are duplicated in the data set
        ]
    '''
    #TODO: Use this to check for conflicting name information 
    def validate_no_duplicates(df: pd.DataFrame, col: str) -> Tuple[bool, List]:
        #list of duplicate values under col in the df
        duplicates = df[df.duplicated(col, keep=False)][col].unique()

        if(len(duplicates) > 0):
            return True, duplicates
        return False, []
    

    '''
    Confirms a referencing value in mainDF exists in checkDF
    Args:
        mainDF: DataFrame holding referencing value
        checkDF: DataFrame being referenced
        col: name of the column we're checking TODO: do we need two of these (for generality, may be forced when i receive pdf)
    Return:
        Tuple[
            bool: True if has duplicates, False if not
            List: List of values that are duplicated in the data set
        ]
    '''
    def validate_foreignKeys_exists(mainDF: pd.DataFrame, checkDF: pd.DataFrame, col: str) -> Tuple[bool, List]:
        valuesToCheck = mainDF[col]
        #check all values in column to ensure they exist in the referenced table
        missing = ~valuesToCheck.isin(checkDF[col])
        uncontainedFKs = valuesToCheck[missing].unique().tolist()
        containsFK = len(uncontainedFKs) == 0


        return containsFK, uncontainedFKs
