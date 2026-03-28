# Python Template

This is template for starting to code using python. It has functions for logging, inputting parameters in CLI and setting variable in .yaml file.

## Logging

It is very inportant to log to inspect processing and result

1. Suppot for boyh Asynchrous and Synchronous logging
2. Configure log file path and yaml file path
3. Log traceback of unhandled exception in main thread and sub thread
4. Manage timestamp by microsecond precision
5. Log in console, file, and email
6. Display color in console by log level using colorlog library
7. Rotate file based on time and file size
8. Email uses Gmail's SMTP settings in the yaml file

## Parameters in CLI

It use click libarary to configure inputting parameters.

## Setting variable in .yaml file

It use pyyaml library to read .yaml file and set variables.

## Profile

### Measure execution time

It measure execution time of function like tic and toc of MATLAB
