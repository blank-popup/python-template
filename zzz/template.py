import logging
from pathlib import Path

import click

from aha.profile.time import tictoc


logger = logging.getLogger(__name__)

@click.group()
def cli():
    """Sample CLI of template module"""
    pass

@cli.command()
@click.option(
    '-zs', '--src',
    type=click.Path(exists=True),
    required=True,
    help='directory path of src'
)
@click.option(
    '-zd', '--dest',
    type=click.Path(),
    help='file path of dest'
)
@tictoc
def command0(src, dest):
    """Get src(directory) and dest(file)"""
    src_path = Path(src).resolve()
    logger.info(f"Source path: {src_path}")
    
    # dest does not exist
    if not dest:
        dest_path = src_path.with_suffix('.zip')
        logger.info(f"Destination path not provided. Using default: {dest_path}")
    else:
        dest_path = Path(dest).resolve()
        logger.info(f"Destination path: {dest_path}")

    test_logging()

@cli.command()
@click.option(
    '-zs', '--src',
    type=click.Path(exists=True),
    required=True,
    help='file path of src'
)
@click.option(
    '-zd', '--dest',
    type=click.Path(),
    help='directory path of dest'
)
@tictoc
def command1(src, dest):
    """Get src(file) and dest(directory)"""
    src_path = Path(src).resolve()
    logger.info(f"Source path: {src_path}")

    # dest does not exist
    if not dest:
        dest_path = src_path.parent / src_path.stem
        logger.info(f"Destination path not provided. Using default: {dest_path}")
    else:
        dest_path = Path(dest).resolve()
        logger.info(f"Destination path: {dest_path}")

    test_logging()

def test_logging():
    # Print log messages at various levels to demonstrate the logging configuration.
    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")
    # Critical messages will also be sent via email (requires .yaml configuration)
    # logger.critical("Critical message")
