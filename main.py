import logging

import click

from aha.logit.config import setup_async_logging
from aha.measure.time import test_tictoc


# Create a logger instance at the module level
logger = logging.getLogger(__name__)

# Configure the command-line interface using Click
@click.command()
@click.option('--logpath', default='logs/template.log', help='LOG file path')
@click.option('--yamlpath', default='template.yaml', help='YAML file path')
def main(logpath, yamlpath):
    # Initialize the logging system with asynchronous settings
    setup_async_logging(logpath=logpath, yamlpath=yamlpath)

    # Print log messages at various levels to demonstrate the logging configuration.
    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")
    # Critical messages will also be sent via email (requires .yaml configuration)
    # logger.critical("Critical message")

    test_tictoc()

if __name__ == "__main__":
    main()
