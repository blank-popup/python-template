import logging

import click

from aha.logit.config import setup_async_logging_from_yaml
from zzz import template


# Create a logger instance at the module level
logger = logging.getLogger(__name__)

# Configure the command-line interface using Click
CONTEXT_SETTINGS = {
    # view the help message with -h or --help
    'help_option_names': ['-h', '--help'],
    # view the default values of options in the help message
    'show_default': True
}

@click.group(context_settings=CONTEXT_SETTINGS)
@click.option(
    '-yp', '--yamlpath',
    default='aha.yaml',
    help='YAML file path'
)
def cli(yamlpath):
    """Sample CLI"""
    setup_async_logging_from_yaml(yamlpath=yamlpath)

# Register the commands from the template module
cli.add_command(template.command0)
cli.add_command(template.command1)


if __name__ == '__main__':
    cli()
