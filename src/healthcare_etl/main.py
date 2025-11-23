from .pipeline import ETLPipeline


def main():
    data_pipeline = ETLPipeline()
    data_pipeline.run()


if __name__ == '__main__':
    main()
