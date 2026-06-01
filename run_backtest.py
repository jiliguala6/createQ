from etf_analyzer_v2 import ETFAnalyzerV2
from etf_config import ETF_LIST # 导入 ETF 列表
import logging
from logger import setup_logger # 假设 logger.py 提供 setup_logger

# 设置日志记录器
logger = setup_logger('backtest_runner', 'backtest_runner.log')

def main():
    logger.info("Starting daily backtest run for all configured ETFs.")

    successful_backtests = 0
    failed_etfs = []

    # 遍历 ETF_LIST 中的所有 ETF
    etf_symbols = list(ETF_LIST.keys()) # 获取符号列表
    total_etfs = len(etf_symbols)
    logger.info(f"Found {total_etfs} ETFs in config to backtest.")

    for i, etf_symbol in enumerate(etf_symbols):
        logger.info(f"--- Backtesting ETF {i+1}/{total_etfs}: {etf_symbol} ---")

        try:
            # 创建分析器实例 - 假设数据已由 analysis job 下载
            logger.info(f"Creating analyzer instance for {etf_symbol} backtest...")
            analyzer = ETFAnalyzerV2(etf_symbol)
            logger.info(f"Analyzer instance for {etf_symbol} created.")

            # 运行历史回测
            logger.info(f"Running historical backtest for {etf_symbol}...")
            # 注意：这里假设 backtest_historical_index 会处理自己的输出/报告
            analyzer.backtest_historical_index()
            logger.info(f"Historical backtest for {etf_symbol} completed.")
            successful_backtests += 1

        except FileNotFoundError:
            logger.error(f"Data file for {etf_symbol} not found. Cannot run backtest. Ensure the daily analysis job ran successfully first.")
            failed_etfs.append(etf_symbol)
            continue # 跳到下一个 ETF
        except Exception as e:
            logger.error(f"An unexpected error occurred during backtest for {etf_symbol}: {e}", exc_info=True)
            failed_etfs.append(etf_symbol)
            continue # 跳到下一个 ETF

        logger.info(f"--- Finished backtesting ETF: {etf_symbol} ---")

    logger.info(f"Daily backtest run finished. Successfully backtested {successful_backtests}/{total_etfs} ETFs.")
    if failed_etfs:
        logger.warning(f"Failed to backtest the following ETFs: {', '.join(failed_etfs)}")

if __name__ == "__main__":
    main()
