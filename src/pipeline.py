#ETL pipeline representation handling healthcare data
#TODO: Clean and format data
#TODO: save outputs to files
#TODO: report generator
#TODO: replace prints with proper logs
#TODO: add more input validations (not in problem spec)
#TODO: Add unit tests (not in problem spec)
import pandas as pd
from pathlib import Path
from typing import Tuple
from dataValidator import DataValidator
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
        #validate data
        memberIdDuplicates = DataValidator.validate_no_duplicates(member_info.copy(), 'member_id')
        if(not memberIdDuplicates[0]):
            print('No duplicates!')
        else:
            print('Duplicates Found: ', memberIdDuplicates[1])

        fkCheck = DataValidator.validate_foreignKeys_exists(paid_info.copy(), member_info.copy(), 'member_id')
        if(not fkCheck[0]):
            print('member_id/s not matching: ', fkCheck[1])


    #Activation method for the data pipeline
    def run(self) -> None:
        try:
            member_info_df, member_paid_df = self.load_data()
            self.validate_data(member_info_df, member_paid_df)
            print('Member Info Raw: \n', member_info_df)
            print('Member Payment Raw: \n', member_paid_df)
        except Exception as e:
            print(e)


#TODO:current driver, change to its own file in the future
if __name__ == '__main__':
    data_pipeline = ETLPipeline()
    data_pipeline.run()
