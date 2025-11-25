HEALTHCARE ETL Pipeline

A robust and expandable solution for processing healthcare member and transaction records

#Overivew:
This pipeline extracts, transforms/cleans, then loads the provided data, performing
validation, cleaning, and transformations necessary for further analysis

#Prerequisites, using:
Python 3.12.5
pip 25.2
pandas 2.0+

#Installation:
1. Clone Repository: 
    git clone https://github.com/ejp1931/healthcare-etl-pipeline.git
2. Navigate into the project root:
    cd healthcare-etl-pipeline
3. Install dependencies: 
    pip install -r requirements.txt
4. Ensure proper dependency versions:
    python3 --version
    pip --version

#Expected inputs in data/input/ directory:
    memberInfo.csv (memberId: int, firstName: str, lastName: str)
    memberPaidInfo.csv (memberId: int, fullName: str, paidAmount: int/float)

#Running:
cd path/healthcare-etl-pipeline
python3 -m src.healthcare_etl.main

#After running:
After a successful run, check the following directories:
    data/output/cleaned_data/cleanedData-YYY-MM-DD.csv (cleaned and merged data)
    data/output/reports/report-YYYY-MM-DD.csv (saved report info)
    logs/etl-pipeline-log-YYYY-MM-DD.log (debug logs)


#Expected Output:
    1. General running information printed to command line
    2. Debug information printed to report_[todays-date].txt in healthcare-etl-pipeline/data/output/  reports/...
    3. Clean data is saved to cleanedData-[todays-data].txt in healthcare-etl-pipeline/data/output/cleanedData

#Debugging:
    1. Check logs for guidance to determine where the program failed
    2. Ensure .csv's in healthcare-etl-pipeline/data/input/... match the specified path in config.py
    3. Ensure MEMBER_INFO_FILE and MEMBER_PAID_FILE paths specified in config match yours
    4. Ensure MEMBER_INFO_COLS match the columns provided in the MEMBER_INFO_FILE in config
    5. Ensure MEMBER_PAID_COLS match the columns provided in the MEMBER_PAID_FILE in config