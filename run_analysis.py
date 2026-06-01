from etf_analyzer_v2 import ETFAnalyzerV2
from etf_crawler import ETFCrawler
from etf_config import ETF_LIST # 导入 ETF 列表
import logging # 建议使用日志记录代替 print
from logger import setup_logger # 假设 logger.py 提供 setup_logger
import os
from datetime import datetime

# 设置日志记录器
logger = setup_logger('analysis_runner', 'analysis_runner.log')
REPORT_DIR = "reports" # 定义报告存储目录

def generate_and_save_report(results):
    """根据分析结果生成报告并保存到文件"""
    try:
        # 创建报告目录（如果不存在）
        os.makedirs(REPORT_DIR, exist_ok=True)

        # 获取当前日期
        today_str = datetime.now().strftime("%Y-%m-%d")
        report_filename = os.path.join(REPORT_DIR, f"analysis_report_{today_str}.txt")

        logger.info(f"Generating analysis report: {report_filename}")

        report_content = f"ETF 分析报告 - {today_str}\n"
        report_content += "=" * 30 + "\n\n"

        if not results:
            report_content += "没有 ETF 分析结果可报告。\n"
        else:
            # 按符号排序，使报告更一致
            sorted_symbols = sorted(results.keys())
            for symbol in sorted_symbols:
                result = results[symbol]
                report_content += f"ETF: {symbol}\n"
                # 假设 result 是 analyze_market_state 返回的字符串或记录的错误信息
                report_content += f"状态: {result if result is not None else '未提供分析结果'}\n" # 处理 None 的情况
                report_content += "-" * 20 + "\n"

        # 写入文件
        with open(report_filename, 'w', encoding='utf-8') as f:
            f.write(report_content)

        logger.info(f"Report successfully saved to {report_filename}")

    except Exception as e:
        logger.error(f"Failed to generate or save analysis report: {e}", exc_info=True)


def main():
    logger.info("Starting daily analysis run for all configured ETFs.")
    # 创建 ETFCrawler 实例 (一次性)
    try:
        crawler = ETFCrawler()
        logger.info("ETFCrawler instance created successfully.")
    except Exception as e:
        logger.error(f"Failed to create ETFCrawler instance: {e}", exc_info=True)
        return # 如果爬虫无法初始化，则退出

    successful_analyses = 0
    failed_etfs = []
    analysis_results = {} # 用于存储每个 ETF 的分析结果

    # 遍历 ETF_LIST 中的所有 ETF
    etf_symbols = list(ETF_LIST.keys()) # 获取符号列表
    total_etfs = len(etf_symbols)
    logger.info(f"Found {total_etfs} ETFs in config to process.")

    for i, etf_symbol in enumerate(etf_symbols):
        logger.info(f"--- Processing ETF {i+1}/{total_etfs}: {etf_symbol} ---")
        etf_result = None # 当前 ETF 的结果

        # --- 数据下载步骤 ---
        logger.info(f"Attempting to download latest data for {etf_symbol}...")
        try:
            crawler.get_etf_data(etf_symbol)
            logger.info(f"Data download for {etf_symbol} completed.")
        except Exception as e:
            logger.error(f"Failed to download data for {etf_symbol}: {e}", exc_info=True)
            logger.warning(f"Skipping analysis for {etf_symbol} due to download error.")
            failed_etfs.append(etf_symbol)
            analysis_results[etf_symbol] = "数据下载失败" # 记录失败状态
            continue # 跳到下一个 ETF
        # --- 数据下载结束 ---

        # --- 创建和运行分析器 ---
        try:
            # 创建ETF分析器实例
            logger.info(f"Creating analyzer instance for {etf_symbol}...")
            analyzer = ETFAnalyzerV2(etf_symbol)
            logger.info(f"Analyzer instance for {etf_symbol} created.")

            # 运行市场状态分析
            logger.info(f"Running market state analysis for {etf_symbol}...")
            # 假设 analyze_market_state 返回一个字符串结果
            etf_result = analyzer.analyze_market_state()
            logger.info(f"Market state analysis for {etf_symbol} completed.")
            # 只有在分析成功时才计数
            if etf_result is not None and "失败" not in str(etf_result) and "错误" not in str(etf_result):
                 successful_analyses += 1

        except FileNotFoundError:
             logger.error(f"Data file for {etf_symbol} not found after download attempt. Skipping analysis.")
             failed_etfs.append(etf_symbol)
             etf_result = "数据文件未找到" # 记录失败状态
             # 不再 continue，仍然记录结果
        except Exception as e:
            logger.error(f"An error occurred during analysis for {etf_symbol}: {e}", exc_info=True)
            failed_etfs.append(etf_symbol)
            etf_result = f"分析时出错: {e}" # 记录错误信息
            # 不再 continue，仍然记录结果
        # --- 分析结束 ---

        analysis_results[etf_symbol] = etf_result # 存储当前 ETF 的结果（成功或失败信息）
        logger.info(f"--- Finished processing ETF: {etf_symbol} ---")

    logger.info(f"Daily analysis run finished. Successfully analyzed {successful_analyses}/{total_etfs} ETFs.")
    unique_failed_etfs = sorted(list(set(failed_etfs))) # 去重并排序
    if unique_failed_etfs:
        logger.warning(f"Failed to fully process or encountered errors for the following ETFs: {', '.join(unique_failed_etfs)}")

    # --- 生成并保存报告 ---
    generate_and_save_report(analysis_results)
    # --- 报告结束 ---

    # 历史回测已从此脚本移除

if __name__ == "__main__":
    main()
