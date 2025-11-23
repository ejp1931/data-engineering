#ETL pipeline representation handling healthcare data
#TODO: Format output
#TODO: save outputs to files
#TODO: report generator
#TODO: replace prints with proper logs
#TODO: add more input validations (not in problem spec)
#TODO: Add unit tests (not in problem spec)
import pandas as pd
from pathlib import Path
from typing import Tuple
from dataValidator import DataValidator
from dataCleaner import DataCleaner

from config import Config


class ETLPipeline:

    def __init__(self, config: Config = Config):
        self.config = config
        print('Pipeline Instantiated')
        
    def load_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        print('Loading Data')

        #make sure files exist
        if(not self.config.MEMBER_INFO_FILE.exists()):
            raise FileNotFoundError("Can't find memberInfo file")
        
        if(not self.config.MEMBER_PAID_FILE.exists()):
            raise FileNotFoundError("Can't find memberPaidInfo file")
        
        #load in data
        member_info_df = pd.read_csv(self.config.MEMBER_INFO_FILE)
        member_paid_df = pd.read_csv(self.config.MEMBER_PAID_FILE)
        
        return member_info_df, member_paid_df
    
    '''
    Validates Inputs using DataValidator class
    Args:
        member_info: DataFrame of memberInfo.csv, raw
        paid_info: DataFrame of memberPaidInfo.csv, raw
    '''
    def validate_data(self, member_info: pd.DataFrame, paid_info: pd.DataFrame) -> None:
        print('Validating inputs!')
        #validate data

        #validate member_info has necessary columns
        print('Validating types...')
        try:
            for name, type in self.config.MEMBER_INFO_COLS.items():
                DataValidator.validate_columns(member_info, name)
            #validate paid_info has necessary columns
            for name, type in self.config.MEMBER_PAID_COLS.items():
                DataValidator.validate_columns(paid_info, name)
        except Exception as e:
            print(f"Couldn't Validate! Exception: {e}")
        
    def clean_data(self, member_info: pd.DataFrame, paid_info: pd.DataFrame) -> pd.DataFrame:
        print('Cleaning data...')
        #avoid changing original data
        member_info = member_info.copy()
        paid_info = paid_info.copy()

        #Force into proper types
        print('Cleaning types... ')
        for col, type in self.config.MEMBER_INFO_COLS.items():
            member_info = DataCleaner.clean_data_types(member_info, col, type)

        for col, type in self.config.MEMBER_PAID_COLS.items():
            paid_info = DataCleaner.clean_data_types(paid_info, col, type)

        #Check for name conflicts by member_id
        print('Checking for duplicate member_ids with different names')
        member_info = DataCleaner.clean_name_conflicts(member_info, id_col = 'member_id', name_cols = ['first_name', 'last_name'])

        #create 'full_name' column
        member_info['full_name'] = (
            member_info['first_name'].str.strip() + ' ' + 
            member_info['last_name'].str.strip()
        )

        #Clean member_id references in paid_info
        print('Checking FK relationships...')
        paid_info = DataCleaner.clean_foreign_keys(paid_info, member_info, 'member_id')

        #Join on member_id
        clean_data = member_info.merge(
            paid_info[['member_id', 'paid_amount']],
            on='member_id',
            how='left'
        )
        #replace nulls with 0
        clean_data['paid_amount'] = clean_data['paid_amount'].fillna(0)
        return clean_data

    #Activation method for the data pipeline
    def run(self) -> None:
        try:
            member_info_df, member_paid_df = self.load_data()
            self.validate_data(member_info_df, member_paid_df)

            cleaned_and_merged_df = self.clean_data(member_info_df, member_paid_df)
            print(f'Cleaned DataFrame: \n{cleaned_and_merged_df}')
        except FileNotFoundError as e:
            print(f"File not found: {e}")
        except ValueError as e:
            print(f"Validation Error: {e}")
        except Exception as e:
            print(f"Unexpected Error: {e}")


#TODO:current driver, change to its own file in the future
if __name__ == '__main__':
    data_pipeline = ETLPipeline()
    data_pipeline.run()
