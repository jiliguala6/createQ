"""测试ETFAnalyzerV2的功能"""

from etf_analyzer_v2 import ETFAnalyzerV2
import sys

def main():
    try:
        # 初始化分析器
        analyzer = ETFAnalyzerV2('TMF')
        
        # 运行市场分析
        gf_index, signal, position, contributions = analyzer.analyze_market_state()
        
        # 打印分析结果
        print("\n分析结果汇总:")
        print("-" * 40)
        print(f"贪恐指数: {gf_index:.2f}")
        print(f"交易信号: {signal}")
        print(f"建议仓位: {position*100:.0f}%")
        print("\n因子贡献:")
        for factor, value in contributions.items():
            print(f"{factor:10}: {value:+.2f}")
        
        # 确保所有输出都被显示
        sys.stdout.flush()
        
    except Exception as e:
        print(f"测试过程中出现错误: {str(e)}")
        raise

if __name__ == "__main__":
    main() 