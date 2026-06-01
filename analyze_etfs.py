"""ETF分析脚本"""

from etf_analyzer import ETFAnalyzer
from etf_config import ETF_LIST
import argparse
from datetime import datetime

def analyze_etfs(symbols=None):
    """分析指定ETF的数据
    
    Args:
        symbols: ETF代码列表，如果为None则分析所有配置的ETF
    """
    analyzer = ETFAnalyzer()
    
    if symbols is None:
        symbols = list(ETF_LIST.keys())
    
    print('\nETF分析报告')
    print(f'分析时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print('-' * 60)
    
    success_count = 0
    for symbol in symbols:
        if symbol not in ETF_LIST:
            print(f'警告：{symbol} 不在ETF配置列表中')
            continue
            
        try:
            report = analyzer.calculate_composite_score(symbol)
            if report:
                print(f"\n{report['symbol']} ({ETF_LIST[symbol]}) 分析结果:")
                print(f"当前价格: ${report['current_price']:.2f}")
                print(f"综合得分: {report['composite_score']}")
                print(f"交易信号: {report['signal']}")
                print(f"市场指数得分: {report['market_score']}")
                print(f"价格得分: {report['price_score']}")
                print(f"波动率得分: {report['volatility_score']}")
                print(f"趋势得分: {report['trend_score']}")
                print(f"数据更新时间: {report['last_update']}")
                print('-' * 60)
                success_count += 1
        except Exception as e:
            print(f"分析 {symbol} 时出错: {str(e)}")
            continue
    
    print(f'\n分析完成: 成功分析 {success_count}/{len(symbols)} 个ETF')

def main():
    parser = argparse.ArgumentParser(description='分析ETF数据')
    parser.add_argument('--symbols', nargs='+', help='要分析的ETF代码列表，例如：SPY QQQ')
    args = parser.parse_args()
    
    analyze_etfs(args.symbols)

if __name__ == '__main__':
    main() 