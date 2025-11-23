#main ETL pipeline representation handling healthcare data

import pandas as pd
from pathlib import Path
from typing import Tuple
from config import Config



class ETLPipeline:

    def __init__(self, config: Config = Config):
        self.config = config
        print('Pipeline created')
        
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
    
    def run(self) -> None:
        try:
            member_info_df, member_paid_df = self.load_data()
            print('Member Info Raw: \n', member_info_df)
            print('Member Payment Raw: \n', member_paid_df)
        except Exception as e:
            print(e)



if __name__ == '__main__':
    data_pipeline = ETLPipeline()
    data_pipeline.run()