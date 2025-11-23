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

    #deliverable outputs
    CLEAN_DATA_FILE = OUTPUT_DIR / "cleaned_member_data.csv"
    REPORT_FILE = OUTPUT_DIR / "report.txt"

    #validating input columns
    INPUT_VALIDATION = {
        'required_cols_info' : ['member_id', 'first_name', 'last_name'],
        'required_cols_paid' : ['member_id', 'paid_amount']
    }

    #output table info
    OUTPUT_COLUMNS = [
        'member_id',
        'full_name',
        'paid_amount'
    ]

    