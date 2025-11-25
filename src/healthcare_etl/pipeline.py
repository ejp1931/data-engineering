#ETL pipeline representation handling healthcare data
#TODO: add more input validations (not in problem spec)
#TODO: Add unit tests (not in problem spec)
import pandas as pd
from pathlib import Path
from typing import Tuple
import csv
import logging
import numpy as np

from .dataValidator import DataValidator
from .dataCleaner import DataCleaner
from .config import Config


class ETLPipeline:

    '''
    Constructor for ETL pipeline
    Args:
        Config: the configuration to use for loading and interpreting raw data and specifying output requirements
    '''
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

        self.logger.info('\nPipeline Instantiated')
        #Create validator and cleaner so logger can be shared
        self.data_validator = DataValidator(self.logger)
        self.data_cleaner = DataCleaner(self.logger)

    '''
    Loads data using the ETLPipeline instance's config
    Args:
    Returns:
        Tuple[pd.DataFrame, pd.DataFrame]: the two dataframes we are intending to loading in from csv using config information
    '''
    #TODO: Adding a chunk_load_data method if taking in larger data sets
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


        #Add full name column to member_info
        member_info = self.data_cleaner.names_to_full(member_info, 'firstName', 'lastName', 'fullName')

        #Add first and last name columns to paid_info
        paid_info = self.data_cleaner.full_to_names(paid_info, 'firstName', 'lastName', 'fullName')
        #Check for name conflicts by member_id
        self.logger.info('Checking for naming conflicts...')
        #Check for naming conflicts between frist, last, and full names now in both tables. Order shouldnt matter?
        member_info, paid_info = self.data_cleaner.remove_col_conflicts(member_info, paid_info, 'memberId', 'fullName', True)
        member_info, paid_info = self.data_cleaner.remove_col_conflicts(member_info, paid_info, 'memberId', 'firstName', True)
        member_info, paid_info = self.data_cleaner.remove_col_conflicts(member_info, paid_info, 'memberId', 'lastName', True)

        #Clean member_id references in paid_info
        self.logger.info('Checking FK relationships...')
        paid_info = self.data_cleaner.clean_foreign_keys(paid_info, member_info, 'memberId')

        #Join on member_id
        clean_data = member_info.merge(
            paid_info[['memberId', 'paidAmount']],
            on='memberId',
            how='left'
        )
        #replace nulls with 0
        clean_data['paidAmount'] = clean_data['paidAmount'].fillna(0)
        return clean_data[['memberId', 'fullName', 'paidAmount']]
    
    '''
    Saves cleaned_data to csv
    '''
    def save_cleaned_data(self, cleaned_data: pd.DataFrame, save_path: str) -> None:
        self.logger.info(f'Saved cleaned_data csv to {self.config.SAVE_CLEANED_DATA_PATH}')
        cleaned_data.to_csv(save_path, index=False)
        print(f'Saved cleaned_data csv to {self.config.SAVE_CLEANED_DATA_PATH}')

    '''
    Generate a report.txt file (date specific in config) using a merged, cleaned_data file.
    '''
    def generate_and_print_report(self, cleaned_data: pd.DataFrame):
        cleaned_data = cleaned_data.copy()
        self.logger.info('Generating Report...')
        #highest amount in a single transaction:
        self.logger.info('Building report string')
        report_to_print = f'Healthcare Data Pipeline Report: \n\n'
        highest_paid_amount = cleaned_data.sort_values(by='paidAmount', ascending=False, inplace=False).iloc[0]
        report_to_print += f"Member of highest value transaction:\n\n{highest_paid_amount}\n\n"
        #total_amounts
        total_amounts = cleaned_data['paidAmount'].sum()
        
        report_to_print += f"Total Amount Paid: \n\n{total_amounts}\n\n"
        #print the finalized report string
        self.print_report(report_to_print)

    '''
    Prints the report created by generate_and_print_report above
    '''
    def print_report(self, report: str) -> None:
        self.logger.info('Writing report to file ')
        with open(self.config.SAVE_REPORT_PATH, 'w') as report_file:
            writer = csv.writer(report_file)
            for line in report.splitlines():
                writer.writerow([line])
        self.logger.info(f'Printed report data/output/reports directory')
        print(f'Printed report to data/output/reports directory\n: {report}')

    #Activation method for the data pipeline
    def run(self) -> None:
        try:
            print('Pipeline initiated and running!')
            #Load data
            print('Loading in member info and memmber paid info...')
            #TODO: Include another load_data() dependent on the size of the csv
            #If CSV is too large, need a chunk-loading method
            member_info_df, member_paid_df = self.load_data()

            #Data Validation
            print('Validating loaded data...')
            self.validate_data(member_info_df, member_paid_df)

            #clean data
            print('Cleaning loaded data...')
            cleaned_and_merged_df = self.clean_data(member_info_df, member_paid_df)

            #save clean data to the output path specified in config
            print('Saving cleaned data to ouput directory...')
            self.save_cleaned_data(cleaned_and_merged_df, self.config.SAVE_CLEANED_DATA_PATH)

            #generate the report using cleaned data df
            print('Generating report...')
            self.generate_and_print_report(cleaned_and_merged_df)

            self.logger.info('Process terminated successfully!')
            print('Process Terminated Successfully!\n\n')
        except FileNotFoundError as e:
            print(f"Input file not found! Name input files comparable to example or edit config file: {e}")
            self.logger.critical(f"File not found, make sure config matches data directory: {e}")
        except ValueError as e:
            print(f"Error validating inputs! Make sure columns in inputs match config.py file: {e}")
            self.logger.critical(f"Validation Error, make sure config matches data provided: {e}")
        except Exception as e:
            print("Unexpected error: {e}")
            self.logger.critical(f"Unexpected Error: {e}")

            
    
