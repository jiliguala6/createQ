"""ETF分析器 - 基于多维度市场特征的情绪量化系统"""

import os
import pandas as pd
import numpy as np
from datetime import datetime
import ta

class ETFAnalyzer:
    def __init__(self, etf_symbol, data_dir='data'):
        """初始化ETF分析器"""
        self.etf_symbol = etf_symbol
        self.data_dir = data_dir
        self.etf_data = None
        self.index_data = None
        self.vix_data = None
        
        # 初始化权重配置
        self.weights = {
            'spatial': 0.25,    # 空间维度权重
            'volatility': 0.25, # 波动维度权重
            'temporal': 0.25,   # 时间维度权重
            'volume': 0.25      # 成交量维度权重
        }
        
        # 初始化参数配置
        self.params = {
            'lookback_window': 252,  # 回溯窗口(一年交易日)
            'vol_window': 20,        # 波动率计算窗口
            'ma_short': 20,          # 短期均线
            'ma_long': 50,           # 长期均线
            'extreme_threshold': 60,  # 极端情绪阈值
            'vol_clip': 3,           # 波动率截断倍数
        }
        
        # 加载数据
        self.load_data()
        
    def normalize(self, value, min_val, max_val):
        """统一映射到[-25,25]区间"""
        if max_val == min_val:
            return 0
        position = (value - min_val) / (max_val - min_val)
        return (position - 0.5) * 2 * 25
        
    def calculate_spatial_score(self):
        """计算空间维度得分"""
        df = self.etf_data.copy()
        
        # 计算52周高低点
        high_52w = df['High'].rolling(self.params['lookback_window']).max()
        low_52w = df['Low'].rolling(self.params['lookback_window']).min()
        
        # 计算相对位置
        current_price = df['Close'].iloc[-1]
        position = (current_price - low_52w.iloc[-1]) / (high_52w.iloc[-1] - low_52w.iloc[-1])
        
        # 计算布林带位置
        indicator_bb = ta.volatility.BollingerBands(df['Close'])
        upper = indicator_bb.bollinger_hband()
        lower = indicator_bb.bollinger_lband()
        bb_position = (current_price - lower.iloc[-1]) / (upper.iloc[-1] - lower.iloc[-1])
        
        # 综合空间得分
        spatial_score = self.normalize(position, 0, 1) * 0.6 + self.normalize(bb_position, 0, 1) * 0.4
        
        return spatial_score
        
    def calculate_volatility_score(self):
        """计算波动维度得分"""
        df = self.etf_data.copy()
        
        # 计算历史波动率
        returns = df['Close'].pct_change()
        vol = returns.rolling(self.params['vol_window']).std() * np.sqrt(252)
        
        # 计算波动率的历史分位数
        vol_current = vol.iloc[-1]
        vol_history = vol.rolling(self.params['lookback_window']).quantile(0.95)
        
        # 波动率标准化（高波动率对应低分）
        vol_score = (1 - min(vol_current / vol_history.iloc[-1], self.params['vol_clip'])) * 50 - 25
        
        return vol_score
        
    def calculate_temporal_score(self):
        """计算时间维度得分"""
        df = self.etf_data.copy()
        
        # 计算双均线趋势
        ma_short = df['Close'].rolling(self.params['ma_short']).mean()
        ma_long = df['Close'].rolling(self.params['ma_long']).mean()
        
        # 计算均线差值
        ma_diff = (ma_short - ma_long) / ma_long
        
        # 计算差值的历史极值
        ma_diff_max = ma_diff.rolling(self.params['lookback_window']).max()
        ma_diff_min = ma_diff.rolling(self.params['lookback_window']).min()
        
        # 标准化趋势得分
        trend_score = self.normalize(ma_diff.iloc[-1], ma_diff_min.iloc[-1], ma_diff_max.iloc[-1])
        
        return trend_score
        
    def calculate_volume_score(self):
        """计算成交量维度得分"""
        df = self.etf_data.copy()
        
        # 计算成交量变化
        volume_ma = df['Volume'].rolling(self.params['ma_short']).mean()
        volume_ratio = df['Volume'] / volume_ma
        
        # 计算成交量比率的历史分位
        vol_ratio_current = volume_ratio.iloc[-1]
        vol_ratio_high = volume_ratio.rolling(self.params['lookback_window']).quantile(0.95)
        vol_ratio_low = volume_ratio.rolling(self.params['lookback_window']).quantile(0.05)
        
        # 标准化成交量得分
        volume_score = self.normalize(vol_ratio_current, vol_ratio_low.iloc[-1], vol_ratio_high.iloc[-1])
        
        # 根据价格方向调整成交量得分
        price_up = df['Close'].iloc[-1] > df['Close'].iloc[-2]
        if price_up:
            volume_score = abs(volume_score)  # 上涨放量为正
        else:
            volume_score = -abs(volume_score)  # 下跌放量为负
            
        return volume_score
        
    def calculate_fear_greed_index(self):
        """计算恐慌贪婪指数"""
        # 计算四个维度的得分
        spatial_score = self.calculate_spatial_score()
        volatility_score = self.calculate_volatility_score()
        temporal_score = self.calculate_temporal_score()
        volume_score = self.calculate_volume_score()
        
        # 加权合成最终得分
        final_score = (
            spatial_score * self.weights['spatial'] +
            volatility_score * self.weights['volatility'] +
            temporal_score * self.weights['temporal'] +
            volume_score * self.weights['volume']
        ) * 4  # 扩展到[-100,100]区间
        
        # 限制在[-100,100]范围内
        final_score = np.clip(final_score, -100, 100)
        
        return final_score
        
    def generate_signal(self):
        """生成交易信号"""
        score = self.calculate_fear_greed_index()
        
        # 根据阈值生成信号
        if score >= self.params['extreme_threshold']:
            signal = 'sell'  # 极端贪婪，卖出信号
        elif score <= -self.params['extreme_threshold']:
            signal = 'buy'   # 极端恐慌，买入信号
        else:
            signal = 'hold'  # 正常波动，持有观察
            
        return signal, score
        
    def get_factor_contributions(self):
        """获取各因子贡献"""
        contributions = {
            'spatial': self.calculate_spatial_score() * self.weights['spatial'],
            'volatility': self.calculate_volatility_score() * self.weights['volatility'],
            'temporal': self.calculate_temporal_score() * self.weights['temporal'],
            'volume': self.calculate_volume_score() * self.weights['volume']
        }
        return contributions
        
    def analyze_market_state(self):
        """分析市场状态"""
        # 计算信号和得分
        signal, score = self.generate_signal()
        contributions = self.get_factor_contributions()
        
        # 输出分析结果
        print("\n市场状态分析报告")
        print("-" * 40)
        print(f"当前ETF: {self.etf_symbol}")
        print(f"贪恐指数: {score:.2f}")
        print(f"交易信号: {signal}")
        print("\n因子贡献分析:")
        for factor, value in contributions.items():
            print(f"{factor}: {value:.2f}")
            
        # 分析市场特征
        if abs(score) > self.params['extreme_threshold']:
            print("\n⚠️ 警告：市场情绪处于极端状态")
            if score > 0:
                print("市场过度乐观，建议降低仓位")
            else:
                print("市场过度悲观，可考虑逐步建仓")
                
        return signal, score, contributions

    def load_data(self):
        """加载数据"""
        try:
            # 加载ETF数据
            etf_file = os.path.join(self.data_dir, f'{self.etf_symbol}.csv')
            if not os.path.exists(etf_file):
                raise FileNotFoundError(f"未找到ETF数据文件: {etf_file}")
            
            self.etf_data = pd.read_csv(etf_file)
            self.etf_data['Date'] = pd.to_datetime(self.etf_data['Date'])
            self.etf_data.set_index('Date', inplace=True)
            
            # 加载指数数据
            self.index_data = {}
            for index in ['SPY', 'QQQ', 'DIA']:
                index_file = os.path.join(self.data_dir, f'{index}.csv')
                if os.path.exists(index_file):
                    df = pd.read_csv(index_file)
                    df['Date'] = pd.to_datetime(df['Date'])
                    df.set_index('Date', inplace=True)
                    self.index_data[index] = df
            
            # 尝试加载VIX数据，但如果不存在也不报错
            vix_file = os.path.join(self.data_dir, '^VIX.csv')
            if os.path.exists(vix_file):
                self.vix_data = pd.read_csv(vix_file)
                self.vix_data['Date'] = pd.to_datetime(self.vix_data['Date'])
                self.vix_data.set_index('Date', inplace=True)
            else:
                print("警告：VIX数据不可用，将使用其他指标进行分析")
            
            # 对齐数据日期
            common_dates = self.etf_data.index
            for index_df in self.index_data.values():
                common_dates = common_dates.intersection(index_df.index)
            
            # 如果有VIX数据，也包含在日期对齐中
            if self.vix_data is not None:
                common_dates = common_dates.intersection(self.vix_data.index)
            
            # 截取共同日期的数据
            self.etf_data = self.etf_data.loc[common_dates]
            for index in self.index_data:
                self.index_data[index] = self.index_data[index].loc[common_dates]
            if self.vix_data is not None:
                self.vix_data = self.vix_data.loc[common_dates]
            
            print(f"数据加载完成，时间范围：{common_dates[0].strftime('%Y-%m-%d')} 到 {common_dates[-1].strftime('%Y-%m-%d')}")
            print(f"总交易日数：{len(common_dates)}")
            
        except Exception as e:
            print(f"数据加载失败: {str(e)}")
            raise

    def get_etf_data(self):
        """获取ETF数据"""
        return self.etf_data

    def get_index_data(self):
        """获取指数数据"""
        return self.index_data

    def get_vix_data(self):
        """获取VIX数据"""
        return self.vix_data 