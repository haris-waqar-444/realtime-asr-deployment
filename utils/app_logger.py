from datetime import datetime
import logging
from logging.handlers import TimedRotatingFileHandler
import os
import pytz

# Ensure the logs directory exists
if not os.path.exists('logs'):
    os.makedirs('logs')

# Define a custom formatter that includes Pakistan Standard Time
class PKTFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None):
        dt = datetime.fromtimestamp(record.created, pytz.timezone('Asia/Karachi'))
        return dt.strftime('%Y-%m-%d %H:%M:%S')

# Create a TimedRotatingFileHandler
file_handler = TimedRotatingFileHandler(
    'logs/app.log', when='midnight', interval=1, backupCount=30
)
file_handler.setFormatter(PKTFormatter('%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'))
file_handler.setLevel(logging.INFO)

# Configure the root logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.addHandler(file_handler)

# Ensure that the log file is rotated at midnight and uses the date in the filename
file_handler.suffix = "%Y-%m-%d"