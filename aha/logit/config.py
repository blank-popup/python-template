import atexit
from datetime import datetime, time
import logging
import logging.handlers
import os
import queue
import sys
import threading

import colorlog
import yaml


class PreciseConsoleFormatter(colorlog.ColoredFormatter):
    """Console Formatter for console handlers that supports microsecond precision in timestamps and colorized output"""
    def formatTime(self, record, datefmt=None):
        # Transform the record.created timestamp into a datetime object
        dt = datetime.fromtimestamp(record.created)
        if datefmt:
            # Add microseconds to the formatted string
            s = dt.strftime(datefmt)
            # %f is for microsecond
            return f"{s}.{dt.strftime('%f')}"
        else:
            return dt.isoformat(sep=' ', timespec='microseconds')

class PreciseFileFormatter(logging.Formatter):
    """Cudtom Formatter for file handlers that supports microsecond precision in timestamps"""
    def formatTime(self, record, datefmt=None):
        # Transform the record.created timestamp into a datetime object
        dt = datetime.fromtimestamp(record.created)
        if datefmt:
            # Add microseconds to the formatted string
            s = dt.strftime(datefmt)
            # %f is for microsecond
            return f"{s}.{dt.strftime('%f')}"
        else:
            return dt.isoformat(sep=' ', timespec='microseconds')

class HTMLSMTPHandler(logging.handlers.SMTPHandler):
    def emit(self, record):
        try:
            import smtplib
            from email.mime.multipart import MIMEMultipart
            from email.mime.text import MIMEText

            # Configure SMTP connection
            port = self.mailport or smtplib.SMTP_PORT
            smtp = smtplib.SMTP(self.mailhost, port)
            
            msg = MIMEMultipart("alternative")
            msg['From'] = self.fromaddr
            msg['To'] = ",".join(self.toaddrs)
            msg['Subject'] = self.getSubject(record)

            # Construct HTML body with a table for better readability
            timestamp = datetime.fromtimestamp(record.created).isoformat(sep=' ', timespec='microseconds')
            html_body = f"""
            <html>
            <body>
                <h2 style="color: red;">[Critical System Error]</h2>
                <table border="1" style="border-collapse: collapse; width: 100%;">
                    <tr style="background-color: #f2f2f2;">
                        <th style="padding: 8px;">timestamp</th><td>{timestamp}</td>
                    </tr>
                    <tr>
                        <th style="padding: 8px;">level</th><td style="color: red;"><b>{record.levelname}</b></td>
                    </tr>
                    <tr style="background-color: #f2f2f2;">
                        <th style="padding: 8px;">message</th><td>{record.getMessage()}</td>
                    </tr>
                </table>
                <p>occurrence location: {record.pathname} (Line: {record.lineno})</p>
            </body>
            </html>
            """
            msg.attach(MIMEText(html_body, "html"))

            if self.username:
                if self.secure is not None:
                    smtp.starttls()
                smtp.login(self.username, self.password)
            
            smtp.sendmail(self.fromaddr, self.toaddrs, msg.as_string())
            smtp.quit()
        except Exception:
            self.handleError(record)

def handle_exception(exc_type, exc_value, exc_traceback):
    # Ignore KeyboardInterrupt(Ctrl+C) to allow graceful shutdown
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    # Logging(transfer to handlers) will automatically include the exception info in the log output
    # exc_info parameter is a tuple of (exc_type, exc_value, exc_traceback) that provides the exception information to the logging system.
    logging.critical("Unhandled Exception", exc_info=(exc_type, exc_value, exc_traceback))

def handle_thread_exception(args):
    logging.critical(f"Unhandled Exception in Thread: {args.exc_type}", exc_info=(args.exc_type, args.exc_value, args.exc_traceback))

__default_logpath = "logs/template.log"
__default_yamlpath = "template.yaml"

def setup_sync_logging(
        logpath=os.path.join(os.path.abspath(os.path.curdir), __default_logpath),
        yamlpath=os.path.join(os.path.abspath(os.path.curdir), __default_yamlpath)):
    setCommonLogging(logpath)

    # 1. Configure common formats
    log_file_format, log_console_format, log_basic_format, date_format = getFormats()

    # handlers
    console_handler = getConsoleHandler(log_console_format, date_format)
    file_handler = getFileHandler(log_file_format, date_format, logpath)
    mail_handler = getEmailHandler(log_file_format, date_format, yamlpath)

    # 2. Configure root logger level
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    
    # Remove existing handlers to prevent duplicate logs if setup_sync_logging is called multiple times
    if root_logger.hasHandlers():
        root_logger.handlers.clear()

    # Add handlers to the root logger
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(mail_handler)

    return root_logger

def setup_async_logging(
        logpath=os.path.join(os.path.abspath(os.path.curdir), __default_logpath),
        yamlpath=os.path.join(os.path.abspath(os.path.curdir), __default_yamlpath)):
    setCommonLogging(logpath)

    # 1. Create a queue for log messages (core of async logging)
    log_queue = queue.Queue(-1)

    # 2. Configure common formats
    log_file_format, log_console_format, log_basic_format, date_format = getFormats()

    # handlers
    console_handler = getConsoleHandler(log_console_format, date_format)
    file_handler = getFileHandler(log_file_format, date_format, logpath)
    mail_handler = getEmailHandler(log_file_format, date_format, yamlpath)

    # 3. Configure a QueueListener that will read log records from the queue and dispatch them to the handlers.
    # This listener will read log records from the queue and dispatch them to the handlers.
    listener = logging.handlers.QueueListener(
        log_queue, console_handler, file_handler, mail_handler, respect_handler_level=True
    )
    listener.start()

    # 4. Configure root logger level (the interface for users to call)
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    
    # Important: Only QueueHandler is registered with the root logger.
    queue_handler = logging.handlers.QueueHandler(log_queue)
    root_logger.addHandler(queue_handler)

    # 5. Register a shutdown hook to ensure the listener is stopped gracefully when the program exits.
    atexit.register(listener.stop)

    return root_logger

def setCommonLogging(logpath=os.path.join(os.path.abspath(os.path.curdir), __default_logpath)):
    # Check if the directory for the log file exists, and create it if it doesn't.
    if os.path.exists(os.path.dirname(logpath)) == False:
        os.makedirs(os.path.dirname(logpath))

    # Register a global exception handler to catch unhandled exceptions in the main thread and log them as critical errors.
    sys.excepthook = handle_exception
    # Register a global exception handler to catch unhandled exceptions in threads and log them as critical errors.
    threading.excepthook = handle_thread_exception

def getFormats():
    # %(pathname)s              Full path to the .py file.
    # %(filename)s              Filename including extension.
    # %(module)s                Module name (no extension).
    # %(funcName)s              Name of the function containing the log call.
    # %(lineno)d                The specific line number in the source code.
    # %(thread)d                Thread ID (numeric).
    # %(threadName)s            Thread name (default: MainThread).
    # %(process)d               Process ID (numeric).
    # %(relativeCreated)d       Time in milliseconds when the Logger was created.
    log_file_format = "[%(asctime)s] [%(levelname)s] [%(threadName)s] [%(name)s.%(funcName)s:%(lineno)d] - %(message)s"
    log_console_format = "[%(asctime)s] [%(levelname)s] [%(name)s:%(lineno)d] - %(message)s"
    log_basic_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    return log_file_format, log_console_format, log_basic_format, date_format

def getConsoleHandler(log_console_format, date_format):
    console_formatter = PreciseConsoleFormatter(
        "%(log_color)s" + log_console_format,
        datefmt=date_format,
        log_colors={
            'DEBUG': 'cyan',
            # 'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'bold_red,bg_white',
        }
    )
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(console_formatter)

    return console_handler

def getFileHandler(log_file_format, date_format, logpath):
    file_formatter = PreciseFileFormatter(log_file_format, datefmt=date_format)
    # file_handler = logging.handlers.RotatingFileHandler(
    #     filename=filepath,
    #     maxBytes=10485760,          # 10MB (10 * 1024 * 1024 bytes)
    #     backupCount=9,              # Backup files to keep (e.g., app.log.1, app.log.2, ..., app.log.9)
    #     encoding="utf-8"
    # )

    # TimeRotatingFileHandler renames the log file at specified time intervals (e.g., daily) and can keep a specified number of backup files.
    file_handler = logging.handlers.TimedRotatingFileHandler(
        filename=logpath,
        when="D",                   # 'D' stands for daily rotation
        interval=1,                 # Rotation interval (1 day)
        atTime=time(2, 0, 0),       # Execution at 2:00 AM
        backupCount=180,
        encoding="utf-8"
    )
    file_handler.setFormatter(file_formatter)

    return file_handler

def getEmailHandler(log_file_format, date_format, yamlpath):

    with open(yamlpath, 'r', encoding='utf-8') as f:
        yamlfile = yaml.full_load(f)

    # SMTP handler for sending critical emails
    email_config = yamlfile['logging']['email']
    mail_handler = HTMLSMTPHandler(
        mailhost=tuple(email_config['mailhost']),
        fromaddr=email_config['fromaddr'],
        toaddrs=email_config['toaddrs'],
        subject="[System Critical] Alert",
        credentials=tuple(email_config['credentials']),
        secure=()
    )    
    mail_handler.setLevel(logging.CRITICAL)
    mail_formatter = PreciseFileFormatter(log_file_format, datefmt=date_format)
    mail_handler.setFormatter(mail_formatter)

    return mail_handler
