#Design Summary:
    This solution creates an expandable, near-industry standard solution
    for a healthcare-export, load, transform (ETL) pipeline. It does so by loading in data, validating that the inputs match the expectations of the pipeline, cleaning the data to be used in further business/modeling application, and outputting both results and a general report on cleaned data within the output directory.

#Simple flowcart:
    Start ->
    main.py driver ->
    Initialize ETLPipeline class with Config, logger, DataValidator and DataCleaner class references->
    Make sure files exist ->
    Validate data ->
    Clean data ->
    Merge data ->
    Save results ->
    Terminate Process with success message

#Architecture decisions:
    Seperated validation and cleaning steps:
        Reasoning:
        -Meets the single responsibility principle
        -allows independent unit testing to be added of solution is expanded or placed into a larger pipeline
        -makes future expansions easier
        Downsides:
        -Increased complexity
        -More files to maintain/debug
    Centralized configuration in Config class:
        Reasoning:
        -Makes deployment easier
        -Easy modification without changing much code
        -Consistent file naming
        -Single source holding schema of inputs
        Downsides:
        -Not currently very secure, more security concerns should be considered when expanding
    Using Pandas for data processing:
        Reasoning:
        -Easy to handle csv inputs
        -Simple functionality for validation, cleaning and manipulating
        Downsides:
        -Memory limitations (should implement chunk loading if using for larger solutions)
    Logging:
        Reasoning:
        -Shows near-industry standards for logging expectations
        -Easier debugging when errors occur
        Downsides:
        -Potentially leaking sensitive data (should mask all variables in log for future development/expansion)
