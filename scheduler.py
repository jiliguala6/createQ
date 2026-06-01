import schedule
import time
import subprocess
import logging
from logger import setup_logger # Assuming logger.py provides setup_logger

# Setup logger for the scheduler
logger = setup_logger('scheduler', 'scheduler.log')

# --- Job for Data Fetching and Analysis ---
def run_analysis_job():
    """Runs the data fetching and analysis script."""
    logger.info("Starting daily analysis job: Running run_analysis.py")
    try:
        # Use python3 based on previous error
        result = subprocess.run(['python3', 'run_analysis.py'], capture_output=True, text=True, check=True)
        logger.info("run_analysis.py finished successfully.")
        logger.info(f"Output:\n{result.stdout}")
        if result.stderr:
            logger.warning(f"Stderr:\n{result.stderr}")
    except subprocess.CalledProcessError as e:
        logger.error(f"run_analysis.py failed with error code {e.returncode}.")
        logger.error(f"Stderr:\n{e.stderr}")
        logger.error(f"Stdout:\n{e.stdout}")
    except FileNotFoundError:
        logger.error("Error: run_analysis.py not found. Make sure the path is correct and you are in the project root.")
    except Exception as e:
        logger.error(f"An unexpected error occurred while running run_analysis.py: {e}")

# --- Job for Backtesting ---
def run_backtest_job():
    """Runs the backtesting script."""
    logger.info("Starting daily backtest job: Running run_backtest.py")
    try:
        # Use python3 based on previous error
        result = subprocess.run(['python3', 'run_backtest.py'], capture_output=True, text=True, check=True)
        logger.info("run_backtest.py finished successfully.")
        logger.info(f"Output:\n{result.stdout}")
        if result.stderr:
            logger.warning(f"Stderr:\n{result.stderr}")
    except subprocess.CalledProcessError as e:
        logger.error(f"run_backtest.py failed with error code {e.returncode}.")
        logger.error(f"Stderr:\n{e.stderr}")
        logger.error(f"Stdout:\n{e.stdout}")
    except FileNotFoundError:
        logger.error("Error: run_backtest.py not found. Make sure the path is correct and you are in the project root.")
    except Exception as e:
        logger.error(f"An unexpected error occurred while running run_backtest.py: {e}")

def main():
    logger.info("Scheduler started. Setting up daily jobs.")

    # Schedule the analysis job every day at 01:00 AM
    schedule.every().day.at("01:00").do(run_analysis_job)
    logger.info("Analysis job scheduled daily at 01:00.")

    # Schedule the backtest job every day at 01:05 AM (slightly after analysis)
    schedule.every().day.at("01:05").do(run_backtest_job)
    logger.info("Backtest job scheduled daily at 01:05.")

    # For testing, you might uncomment these lines:
    # schedule.every(1).minutes.do(run_analysis_job)
    # schedule.every(2).minutes.do(run_backtest_job)
    # logger.info("Using test schedule (every 1/2 minutes).")
    # Run once immediately for testing
    # logger.info("Running jobs immediately for testing...")
    # run_analysis_job()
    # run_backtest_job()

    logger.info("Waiting for the next scheduled run...")

    while True:
        schedule.run_pending()
        time.sleep(60) # Check every 60 seconds

if __name__ == "__main__":
    main()
