Healthcare ETL Pipeline Project
MegazoneCloud D0 Technical Solution

This project forms the beginnings of an expandable ETL data pipeline with:

    Source: 
        data/input/*.csv
    Cleaning/Transformation/Enrichment:
        1. memberInfo cleaned to remove duplicate users by conflicting names
        2. memberPaidInfo cleaned by removing transactions of users not in memberInfo
        3. Determine highest amount paid
        4. Determine total amount paid for all users
    Output to: 
        data/output/
            report.csv -> consists of highest amount paid, total amount paid, and other relevant info
            cleaned_data.csv -> cleaned data from memberInfo and memberPaidInfo inputs

