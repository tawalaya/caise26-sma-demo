
import os
import subprocess

from sma import SustainabilityMeasurementAgent, Config, ReportIO, SMASession, initialize_logging, __version__ as sma_version
import logging
import time
from glob import glob
from string import Template
import pandas as pd

logLevel = os.getenv("LOGLEVEL", "INFO").upper()
# already initialized through the module when importing SMA, so we'll redefine with rich logging
initialize_logging(logLevel, logger_class="rich.logging.RichHandler")
logging.basicConfig(format="%(name)s: %(message)s")
log = logging.getLogger("e2e")
    

def main():
    config = Config.from_file("sma.yaml")
    log.info(f"Creating Agent SMA {sma_version} with config: {config}")
    sma = SustainabilityMeasurementAgent(config,meta= SMASession(
        name="caise",
    ))
    
    # We assume the payment worker is running and processing jobs, which will trigger the SMA to receive events and log them.
    
    # This is a simple time based experiment driver (running for 80s) toggeling the slow_worker twice
    with sma.start_session():
        log.info("Started SMA session, now waiting for events...")
        for i in range(4):
            
            toggle_flag(i % 2 == 0)
            sma.run(flag=str(i%2 == 0))
            time.sleep(30)  # Let it run for a while to collect data with the current flag state

    

def toggle_flag(turn_on: bool):
        log.info(f"Toggling flag to {'ON' if turn_on else 'OFF'}")
        if turn_on:
           subprocess.run([
                "kubectl", "patch", "configmap", "charge-worker-flag",
                "-n", "caise-demo",
                "--type", "merge",
                "-p", '{"data":{"slow_worker":"true"}}'
                ], check=True)
        else:
            subprocess.run([
                "kubectl", "patch", "configmap", "charge-worker-flag",
                "-n", "caise-demo",
                "--type", "merge",
                "-p", '{"data":{"slow_worker":"false"}}'
        ], check=True)
    
if __name__ == "__main__":
    main()