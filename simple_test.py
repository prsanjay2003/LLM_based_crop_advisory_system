
import logging
import time
print("Starting simple script...")
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("test")
logger.info("Logging initialized.")
time.sleep(2)
print("Finished.")
