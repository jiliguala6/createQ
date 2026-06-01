"""测试ETF分析器"""

from etf_analyzer import ETFAnalyzer

def main():
    """主函数"""
    # 初始化分析器
    analyzer = ETFAnalyzer('TMF')
    
    # 获取当前价格信息
    etf_data = analyzer.get_etf_data()
    current_price = etf_data['Close'].iloc[-1]
    previous_price = etf_data['Close'].iloc[-2]
    price_change = ((current_price - previous_price) / previous_price) * 100
    
    print("\n价格信息:")
    print("-" * 40)
    print(f"当前价格: ${current_price:.2f}")
    print(f"日涨跌幅: {price_change:+.2f}%")
    
    # 运行分析
    signal, score, contributions = analyzer.analyze_market_state()
    
    # 打印详细的因子分析
    print("\n各因子得分详情:")
    print("-" * 40)
    print(f"空间维度得分: {analyzer.calculate_spatial_score():.2f}")
    print(f"波动维度得分: {analyzer.calculate_volatility_score():.2f}")
    print(f"时间维度得分: {analyzer.calculate_temporal_score():.2f}")
    print(f"成交量维度得分: {analyzer.calculate_volume_score():.2f}")
    
    # 打印权重信息
    print("\n因子权重配置:")
    print("-" * 40)
    for factor, weight in analyzer.weights.items():
        print(f"{factor}: {weight:.2%}")
    
    # 打印参数配置
    print("\n参数配置:")
    print("-" * 40)
    for param, value in analyzer.params.items():
        print(f"{param}: {value}")

if __name__ == "__main__":
    main() 