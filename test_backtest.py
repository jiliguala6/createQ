"""测试ETFAnalyzerV2的历史回测功能"""

from etf_analyzer_v2 import ETFAnalyzerV2
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def analyze_backtest_results(results_df):
    """分析回测结果"""
    # 1. 信号分析
    signal_counts = results_df['Signal'].value_counts()
    print("\n信号分布:")
    print(signal_counts)
    
    # 2. 分析不同贪恐指数区间的表现
    print("\n不同贪恐指数区间的表现:")
    bins = [-np.inf, -60, -40, -20, 0, 20, 40, 60, np.inf]
    labels = ['极度恐慌', '恐慌', '偏恐慌', '轻度恐慌', '轻度贪婪', '偏贪婪', '贪婪', '极度贪婪']
    results_df['GF_Range'] = pd.cut(results_df['GF_Index'], bins=bins, labels=labels)
    
    for period in ['5d', '10d', '20d']:
        print(f"\n{period}期收益分析:")
        returns_by_range = results_df.groupby('GF_Range')[f'Forward_Return_{period}'].agg(['mean', 'std', 'count'])
        print(returns_by_range.round(4) * 100)
    
    # 3. 分析买卖点的准确性
    print("\n买卖点分析:")
    # 买入信号后的收益
    buy_returns = {
        '5d': results_df[results_df['Signal'] == '买入']['Forward_Return_5d'].mean() * 100,
        '10d': results_df[results_df['Signal'] == '买入']['Forward_Return_10d'].mean() * 100,
        '20d': results_df[results_df['Signal'] == '买入']['Forward_Return_20d'].mean() * 100
    }
    print("\n买入信号后的平均收益:")
    for period, ret in buy_returns.items():
        print(f"{period}: {ret:.2f}%")
    
    # 卖出信号后的收益
    sell_returns = {
        '5d': results_df[results_df['Signal'] == '卖出']['Forward_Return_5d'].mean() * 100,
        '10d': results_df[results_df['Signal'] == '卖出']['Forward_Return_10d'].mean() * 100,
        '20d': results_df[results_df['Signal'] == '卖出']['Forward_Return_20d'].mean() * 100
    }
    print("\n卖出信号后的平均收益:")
    for period, ret in sell_returns.items():
        print(f"{period}: {ret:.2f}%")
    
    # 4. 分析极端情况的准确性
    extreme_fear = results_df[results_df['GF_Index'] <= -60]
    extreme_greed = results_df[results_df['GF_Index'] >= 60]
    
    print("\n极端情况分析:")
    print(f"极度恐慌次数: {len(extreme_fear)}")
    print(f"极度贪婪次数: {len(extreme_greed)}")
    
    if len(extreme_fear) > 0:
        print("\n极度恐慌后的平均收益:")
        for period in ['5d', '10d', '20d']:
            ret = extreme_fear[f'Forward_Return_{period}'].mean() * 100
            print(f"{period}: {ret:.2f}%")
    
    if len(extreme_greed) > 0:
        print("\n极度贪婪后的平均收益:")
        for period in ['5d', '10d', '20d']:
            ret = extreme_greed[f'Forward_Return_{period}'].mean() * 100
            print(f"{period}: {ret:.2f}%")
    
    # 5. 计算信号的成功率
    def calculate_success_rate(df, signal, period):
        signal_df = df[df['Signal'] == signal]
        if len(signal_df) == 0:
            return 0
        if signal == '买入':
            success = (signal_df[f'Forward_Return_{period}'] > 0).sum()
        else:  # 卖出
            success = (signal_df[f'Forward_Return_{period}'] < 0).sum()
        return success / len(signal_df) * 100
    
    print("\n信号成功率:")
    for signal in ['买入', '卖出']:
        print(f"\n{signal}信号:")
        for period in ['5d', '10d', '20d']:
            success_rate = calculate_success_rate(results_df, signal, period)
            print(f"{period}: {success_rate:.2f}%")

def main():
    try:
        # 初始化分析器
        analyzer = ETFAnalyzerV2('TMF')
        
        # 运行历史回测
        results = analyzer.backtest_historical_index()
        
        # 分析回测结果
        analyze_backtest_results(results)
        
        # 确保所有输出都被显示
        sys.stdout.flush()
        
    except Exception as e:
        print(f"回测过程中出现错误: {str(e)}")
        raise

if __name__ == "__main__":
    main() 