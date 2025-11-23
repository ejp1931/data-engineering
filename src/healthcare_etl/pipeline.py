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
import csv
import logging

from .dataValidator import DataValidator
from .dataCleaner import DataCleaner
from .config import Config


class ETLPipeline:

    def __init__(self, config: Config = Config):
        #initialize config
        self.config = config
        #initialize logger
        self.logger = logging.getLogger('etl_log')
        self.logger.setLevel(logging.DEBUG)
        fileHandler = logging.FileHandler(config.LOG_FILE_PATH)
        formatter = logging.Formatter('%(asctime)s: %(name)s: %(levelname)s: %(message)s')
        fileHandler.setFormatter(formatter)
        self.logger.addHandler(fileHandler)

        self.logger.info('Pipeline Instantiated')
        #Create validator and cleaner so logger can be shared
        self.data_validator = DataValidator(self.logger)
        self.data_cleaner = DataCleaner(self.logger)


        
        
        
    def load_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        self.logger.info('Loading Data')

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
        self.logger.info('Validating inputs...')
        #validate data

        self.logger.info('Validating types...')
        try:
            #validate member_info has necessary columns
            for name, type in self.config.MEMBER_INFO_COLS.items():
                self.data_validator.validate_columns(member_info, name)
            #validate paid_info has necessary columns
            for name, type in self.config.MEMBER_PAID_COLS.items():
                self.data_validator.validate_columns(paid_info, name)
        except Exception as e:
            self.logger.warning(f"Couldn't Validate! Exception: {e}")
        
    '''
    Clean validated data
    Args:
        member_info: DataFrame of memberInfo.csv, raw but validated
        paid_info: DataFrame of memberPaidInfo.csv, raw but validated
    '''
    def clean_data(self, member_info: pd.DataFrame, paid_info: pd.DataFrame) -> pd.DataFrame:
        self.logger.info('Cleaning data...')
        #avoid changing original data
        member_info = member_info.copy()
        paid_info = paid_info.copy()

        #Force into proper types
        self.logger.info('Cleaning types... ')
        for col, type in self.config.MEMBER_INFO_COLS.items():
            member_info = self.data_cleaner.clean_data_types(member_info, col, type)

        for col, type in self.config.MEMBER_PAID_COLS.items():
            paid_info = self.data_cleaner.clean_data_types(paid_info, col, type)

        #Check for name conflicts by member_id
        self.logger.info('Checking for duplicate member_ids with different names')
        member_info = self.data_cleaner.clean_name_conflicts(member_info, id_col = 'member_id', name_cols = ['first_name', 'last_name'])

        #create 'full_name' column
        member_info['full_name'] = (
            member_info['first_name'].str.strip() + ' ' + 
            member_info['last_name'].str.strip()
        )

        #Clean member_id references in paid_info
        self.logger.info('Checking FK relationships...')
        paid_info = self.data_cleaner.clean_foreign_keys(paid_info, member_info, 'member_id')

        #Join on member_id
        clean_data = member_info.merge(
            paid_info[['member_id', 'paid_amount']],
            on='member_id',
            how='left'
        )
        #replace nulls with 0
        clean_data['paid_amount'] = clean_data['paid_amount'].fillna(0)
        return clean_data[['member_id', 'full_name', 'paid_amount']]
    
    def save_cleaned_data(self, cleaned_data: pd.DataFrame, save_path: str) -> None:
        cleaned_data.to_csv(save_path)

    def generate_report(self, cleaned_data: pd.DataFrame):
        self.logger.info('Generating Report...')
        #highest amount in a single transaction:
        self.logger.info('Building report string')
        report_to_print = f'Healthcare Data Pipeline Report: \n\n'
        highest_paid_amount = cleaned_data.sort_values(by='paid_amount', ascending=False).iloc[0]
        report_to_print += f"Member of highest value transaction:\n\n{highest_paid_amount}\n\n"

        total_amounts_df = cleaned_data.groupby('full_name').sum('paid_amount')
        total_amounts_df.rename(columns={'paid_amount': 'total_amount_paid'}, inplace=True)
        report_to_print += f"Total Amount Paid per Member: \n\n{total_amounts_df}\n\n"

        self.print_report(report_to_print)

    def print_report(self, report: str):
        self.logger.info('Writing report to file ')
        with open(self.config.SAVE_REPORT_PATH, 'w') as report_file:
            writer = csv.writer(report_file)
            for line in report.splitlines():
                writer.writerow([line])

    #Activation method for the data pipeline
    def run(self) -> None:
        try:
            #Load data
            member_info_df, member_paid_df = self.load_data()
            #Data Validation
            self.validate_data(member_info_df, member_paid_df)
            #clean data
            cleaned_and_merged_df = self.clean_data(member_info_df, member_paid_df)
            #save clean data to the output path specified in config
            self.save_cleaned_data(cleaned_and_merged_df, self.config.SAVE_CLEANED_DATA_PATH)
            #generate the report using cleaned data df
            self.generate_report(cleaned_and_merged_df)
            #to go in report
            print(f'Cleaned DataFrame: \n{cleaned_and_merged_df}')
        except FileNotFoundError as e:
            self.logger.critical(f"File not found, make sure config matches data directory: {e}")
        except ValueError as e:
            self.logger.critical(f"Validation Error, make sure config matches data provided: {e}")
        except Exception as e:
            self.logger.critical(f"Unexpected Error: {e}")
        finally:
            self.logger.info("Process terminated")

    
