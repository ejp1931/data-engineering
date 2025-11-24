from pathlib import Path
import typing
from datetime import date
'''
Configuration specs of the config, intended to be set solely by the developer.
TODO: Take configuration as input and save locally. Prompt user whether to use the saved config or enter their own config info
'''
class Config:
    #Configuration of necessary pipeline details

    #Get date to properly name report and log files
    TODAYS_DATE = date.today().strftime('%Y-%m-%d')

    #Root dir of Project
    ROOT_DIR = Path(__file__).parent.parent.parent

    #Data dirs relative to ROOT_DIR
    INPUT_DIR = ROOT_DIR / 'data' / 'input'
    OUTPUT_DIR = ROOT_DIR / 'data' / 'output'

    #Log file path
    LOG_FILE_PATH = ROOT_DIR / 'logs' / f'etl-pipeline-log-{TODAYS_DATE}.log'

    #raw data sources
    MEMBER_INFO_FILE = INPUT_DIR / "memberInfo.csv"
    MEMBER_PAID_FILE = INPUT_DIR / "memberPaidInfo.csv"

    #Save data path
    SAVE_CLEANED_DATA_PATH = OUTPUT_DIR / "cleaned_data" / f"cleanedData-{TODAYS_DATE}.csv"
    SAVE_REPORT_PATH = OUTPUT_DIR / "reports" / f"report-{TODAYS_DATE}.txt"

    #mandatory cols and type for each table
    MEMBER_INFO_COLS = {
        'memberId': int,
        'firstName': str,
        'lastName': str
    }
    MEMBER_PAID_COLS = {
        'memberId': int,
        'fullName': str,
        'paidAmount': float
    }

    #deliverable outputs
    CLEAN_DATA_FILE = OUTPUT_DIR / "cleaned_member_data.csv"