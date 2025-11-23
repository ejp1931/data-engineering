from pathlib import Path
import typing

class Config:
    #Configuration of necessary pipeline details

    #Root dir of Project
    ROOT_DIR = Path(__file__).parent.parent

    #Data dirs relative to ROOT_DIR
    INPUT_DIR = ROOT_DIR / 'data' / 'input'
    OUTPUT_DIR = ROOT_DIR / 'data' / 'output'

    #raw data sources
    MEMBER_INFO_FILE = INPUT_DIR / "memberInfo.csv"
    MEMBER_PAID_FILE = INPUT_DIR / "memberPaidInfo.csv"

    #mandatory cols and type for each table
    MEMBER_INFO_COLS = {
        'member_id': int,
        'first_name': str,
        'last_name': str
    }
    MEMBER_PAID_COLS = {
        'member_id': int,
        'paid_amount': float
    }

    #deliverable outputs
    CLEAN_DATA_FILE = OUTPUT_DIR / "cleaned_member_data.csv"
    REPORT_FILE = OUTPUT_DIR / "report.txt"