from .pipeline import ETLPipeline

'''
Main driver for healthcare_etl data pipeline
'''
def main():
    data_pipeline = ETLPipeline()
    data_pipeline.run()


if __name__ == '__main__':
    main()
