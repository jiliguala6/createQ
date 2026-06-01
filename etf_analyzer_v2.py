"""ETF分析器V2 - 基于V1优化升级的市场情绪量化系统"""

import os
import pandas as pd
import numpy as np
from datetime import datetime
import ta
import sys

class ETFAnalyzerV2:
    def __init__(self, etf_symbol, data_dir='data'):
        """初始化ETF分析器V2版本"""
        self.etf_symbol = etf_symbol
        self.data_dir = data_dir
        self.etf_data = None
        self.vix_data = None
        
        # 初始化参数配置
        self.params = {
            'lookback_window': 252,  # 一年交易日
            'vol_window': 21,        # 波动率计算窗口
            'ma_short': 20,          # 短期均线
            'ma_long': 50,           # 长期均线
            'position_thresholds': [0.2, 0.8],  # 空间维度分段点
            'vol_clip': 3,           # 波动率截断倍数
            'volume_threshold': 0.015,  # 量价协同阈值
            'extreme_threshold': 60   # 极端情绪阈值
        }
        
        # 初始化权重配置
        self.weights = {
            'spatial': 0.25,    # 空间维度权重
            'volatility': 0.25, # 波动维度权重
            'temporal': 0.25,   # 时间维度权重
            'volume': 0.25      # 成交量维度权重
        }
        
        # 加载数据
        self.load_data()
        
    def enhanced_position(self, price, high, low):
        """非线性位置感知（优化版）"""
        try:
            if high == low:
                return 0
                
            position = (price - low) / (high - low)
            position = np.clip(position, 0, 1)
            
            # 使用对称S型函数
            score = (position - 0.5) * 40  # 降低基础分数范围
            
            # 分段S曲线处理（对称设计）
            if position < 0.3:  # 扩大低位区间
                score = -25 * (1 - position/0.3)**2
            elif position > 0.7:  # 扩大高位区间
                score = 25 * ((position-0.7)/0.3)**2
            else:
                # 中间区域使用线性函数
                score = (position - 0.5) * 50
                
            return float(np.clip(score, -25, 25))
            
        except Exception as e:
            print(f"计算位置得分时出现错误: price={price}, high={high}, low={low}")
            return 0
            
    def directional_volatility(self, returns, window=None):
        """计算定向波动率"""
        if window is None:
            window = self.params['vol_window']
            
        # 计算定向波动
        up_vol = returns[returns > 0].rolling(window).std().fillna(0)
        down_vol = returns[returns < 0].abs().rolling(window).std().fillna(0)
        
        # 构建复合指标
        denominator = up_vol + down_vol
        vol_ratio = np.where(denominator > 1e-6,
                           (up_vol - down_vol) / denominator,
                           0)  # 当分母接近0时返回0
        
        return vol_ratio * 25
        
    def adaptive_trend(self, prices):
        """自适应趋势系统"""
        # 计算短期和长期均线
        ma_short = prices.rolling(self.params['ma_short']).mean()
        ma_long = prices.rolling(self.params['ma_long']).mean()
        
        # 计算趋势强度
        trend = (ma_short - ma_long) / ma_long
        trend_std = trend.rolling(self.params['lookback_window']).std()
        trend_std = np.where(trend_std < 1e-6, 1e-6, trend_std)  # 避免除零
        trend_strength = trend / trend_std
        
        return np.clip(trend_strength * 8, -25, 25)
        
    def clean_volume_signal(self, volume, price):
        """净化相对量能"""
        # 计算量价协同
        price_change = price.pct_change().abs()
        vol_ma = volume.rolling(self.params['vol_window']).mean()
        vol_std = volume.rolling(self.params['vol_window']).std()
        vol_zscore = (volume - vol_ma) / vol_std
        
        # 有效量能指标
        volume_score = np.where(
            price_change > self.params['volume_threshold'],
            vol_zscore * price_change * 20,  # 放量突破加强信号
            vol_zscore * 0.5
        )
        
        return volume_score
        
    def calculate_spatial_score(self, df):
        try:
            current_price = df['Close'].iloc[-1]
            high_52w = df['Close'].rolling(252).max().iloc[-1]
            low_52w = df['Close'].rolling(252).min().iloc[-1]
            
            # 计算相对位置
            position = (current_price - low_52w) / (high_52w - low_52w)
            
            # 使用更激进的S型函数计算
            if position < 0.2:  # 扩大极度低位区间
                score = -50 * (1 - position/0.2)**3  # 使用三次方增加敏感度
            elif position > 0.8:  # 扩大极度高位区间
                score = 50 * ((position-0.8)/0.2)**3
            elif position < 0.4:  # 中低位区间
                score = -30 * (0.4 - position)/0.2
            elif position > 0.6:  # 中高位区间
                score = 30 * (position - 0.6)/0.2
            else:
                score = 0  # 中性区域保持平稳
            
            print(f"\n空间维度计算详情:")
            print(f"当前价格: {current_price:.2f}")
            print(f"52周高点: {high_52w:.2f}")
            print(f"52周低点: {low_52w:.2f}")
            print(f"相对位置: {position:.4f}")
            print(f"空间得分: {score:.2f}")
            
            return float(np.clip(score, -50, 50))
            
        except Exception as e:
            print(f"计算空间维度得分时出现错误: {str(e)}")
            return 0
        
    def calculate_volatility_score(self, df):
        try:
            # 计算波动率
            returns = df['Returns']
            vol = returns.rolling(self.params['lookback_window']).std() * np.sqrt(252)
            vol_ma = vol.rolling(20).mean()
            vol_std = vol.rolling(20).std()
            
            # 计算波动率Z分
            vol_zscore = (vol - vol_ma) / vol_std
            
            # 计算波动率趋势
            vol_trend = vol_ma.diff(5).rolling(5).mean()
            vol_trend = vol_trend / vol_ma * 100  # 转换为百分比变化率
            
            # 波动率得分（非线性计算）
            vol_base_score = -vol_zscore.iloc[-1] * 30  # 基础分数
            
            # 根据波动率趋势调整得分
            if vol_trend.iloc[-1] > 5:  # 波动率快速上升
                vol_score = vol_base_score * 1.5
            elif vol_trend.iloc[-1] < -5:  # 波动率快速下降
                vol_score = vol_base_score * 0.8
            else:
                vol_score = vol_base_score
            
            # 如果有VXX数据，加入计算
            if 'VXX' in df.columns:
                vxx_close = df['VXX']
                vxx_ma = vxx_close.rolling(20).mean()
                vxx_std = vxx_close.rolling(20).std()
                
                vxx_zscore = (vxx_close - vxx_ma) / vxx_std
                
                # VXX趋势
                vxx_trend = vxx_ma.diff(5).rolling(5).mean()
                vxx_trend = vxx_trend / vxx_ma * 100
                
                # VXX得分（非线性计算）
                vxx_base_score = -vxx_zscore.iloc[-1] * 30
                
                if vxx_trend.iloc[-1] > 5:
                    vxx_score = vxx_base_score * 1.5
                elif vxx_trend.iloc[-1] < -5:
                    vxx_score = vxx_base_score * 0.8
                else:
                    vxx_score = vxx_base_score
                
                # 综合得分（加权平均）
                vol_score = vol_score * 0.6 + vxx_score * 0.4
            
            print(f"\n波动维度计算详情:")
            print(f"年化波动率: {vol.iloc[-1]*100:.2f}%")
            print(f"波动率Z分: {vol_zscore.iloc[-1]:.2f}")
            print(f"波动率趋势: {vol_trend.iloc[-1]:+.2f}%")
            if 'VXX' in df.columns:
                print(f"VXX得分: {vxx_score:.2f}")
            print(f"波动率得分: {vol_score:.2f}")
            
            return float(np.clip(vol_score, -50, 50))
            
        except Exception as e:
            print(f"计算波动率维度得分时出现错误: {str(e)}")
            return 0
        
    def calculate_time_score(self, df):
        try:
            # 使用预计算的移动平均线
            ma_short = df['MA20']
            ma_long = df['MA50']
            
            # 计算趋势强度（非线性计算）
            trend = (ma_short - ma_long) / ma_long
            trend_std = trend.rolling(self.params['lookback_window']).std()
            trend_std = np.where(trend_std < 1e-6, 1e-6, trend_std)
            trend_strength = trend / trend_std
            
            # 计算趋势持续性
            trend_direction = np.sign(trend)
            trend_changes = trend_direction.diff().abs()
            trend_stability = 1 - trend_changes.rolling(20).mean()
            
            # 计算趋势动量
            momentum = df['Close'].pct_change(20)
            momentum_ma = momentum.rolling(20).mean()
            momentum_std = momentum.rolling(20).std()
            momentum_zscore = (momentum - momentum_ma) / momentum_std
            
            # 计算基础趋势得分
            base_score = trend_strength.iloc[-1] * 25
            
            # 根据趋势强度进行非线性调整
            if abs(trend_strength.iloc[-1]) > 2:
                trend_score = base_score * 1.5  # 强趋势加强信号
            elif abs(trend_strength.iloc[-1]) < 0.5:
                trend_score = base_score * 0.5  # 弱趋势减弱信号
            else:
                trend_score = base_score
            
            # 根据趋势稳定性和动量调整最终得分
            stability_factor = trend_stability.iloc[-1]
            momentum_factor = np.sign(momentum_zscore.iloc[-1]) * min(abs(momentum_zscore.iloc[-1]), 2)
            
            final_score = float(np.clip(
                trend_score * (1 + stability_factor * 0.2) +  # 稳定性调整
                momentum_factor * 10,                         # 动量调整
                -50, 50
            ))
            
            print(f"\n时间维度计算详情:")
            print(f"短期均线: {ma_short.iloc[-1]:.2f}")
            print(f"长期均线: {ma_long.iloc[-1]:.2f}")
            print(f"趋势强度: {trend_strength.iloc[-1]:.4f}")
            print(f"趋势稳定性: {trend_stability.iloc[-1]:.4f}")
            print(f"动量Z分: {momentum_zscore.iloc[-1]:.4f}")
            print(f"时间得分: {final_score:.2f}")
            
            return final_score
            
        except Exception as e:
            print(f"计算时间维度得分时出现错误: {str(e)}")
            return 0
        
    def calculate_volume_score(self):
        """计算成交量维度得分（优化版）"""
        try:
            df = self.etf_data.copy()
            
            # 计算量价协同
            volume = pd.Series(df['Volume'])
            price = pd.Series(df['Close'])
            price_change = price.pct_change().abs()
            
            # 计算成交量的相对强度
            vol_ma = volume.rolling(self.params['vol_window']).mean()
            vol_std = volume.rolling(self.params['vol_window']).std()
            vol_zscore = (volume - vol_ma) / vol_std
            
            # 计算最终得分
            volume_score = pd.Series(
                np.where(
                    price_change > self.params['volume_threshold'],
                    vol_zscore * price_change * 20,  # 放量突破加强信号
                    vol_zscore * 0.5
                ),
                index=df.index
            )
            
            return float(np.clip(volume_score.iloc[-1], -25, 25))
            
        except Exception as e:
            print(f"计算成交量维度得分时出现错误: {str(e)}")
            return 0
        
    def detect_exhaustion(self, window=14):
        """检测趋势耗竭"""
        df = self.etf_data.copy()
        
        # 计算RSI
        close_diff = df['Close'].diff()
        up = close_diff.clip(lower=0)
        down = -close_diff.clip(upper=0)
        ma_up = up.rolling(window).mean()
        ma_down = down.rolling(window).mean()
        rsi = 100 - (100 / (1 + ma_up / ma_down))
        
        # 计算高点
        price_high = df['Close'].rolling(window).max()
        rsi_high = rsi.rolling(window).max()
        
        # 检测背离
        return (df['Close'].iloc[-1] == price_high.iloc[-1]) & (rsi.iloc[-1] < rsi_high.iloc[-1] * 0.9)
        
    def calculate_fear_greed_index(self):
        """计算贪恐指数（优化版）"""
        try:
            contributions = {}
            
            # 计算空间维度得分
            try:
                spatial_score = float(self.calculate_spatial_score(self.etf_data))
                contributions['spatial'] = spatial_score * self.weights['spatial'] * 4
            except Exception as e:
                print(f"空间维度计算失败: {str(e)}")
            
            # 计算波动维度得分
            try:
                volatility_score = float(self.calculate_volatility_score(self.etf_data))
                contributions['volatility'] = volatility_score * self.weights['volatility'] * 4
            except Exception as e:
                print(f"波动维度计算失败: {str(e)}")
            
            # 计算时间维度得分
            try:
                temporal_score = float(self.calculate_time_score(self.etf_data))
                contributions['temporal'] = temporal_score * self.weights['temporal'] * 4
            except Exception as e:
                print(f"时间维度计算失败: {str(e)}")
            
            # 计算成交量维度得分
            try:
                volume_score = float(self.calculate_volume_score())
                contributions['volume'] = volume_score * self.weights['volume'] * 4
            except Exception as e:
                print(f"成交量维度计算失败: {str(e)}")
            
            # 检查趋势耗竭
            exhaustion = self.detect_exhaustion()
            
            # 计算总分
            final_score = sum(contributions.values())
            
            # 生成信号
            if exhaustion:
                signal = "强制平仓"  # 趋势耗竭信号
            elif final_score >= self.params['extreme_threshold']:
                signal = "卖出"
            elif final_score <= -self.params['extreme_threshold']:
                signal = "买入"
            else:
                signal = "持有"
                
            # 计算建议仓位
            position = self.get_position_size(final_score)
            
            return final_score, signal, position, contributions
            
        except Exception as e:
            print(f"计算贪恐指数时出现错误: {str(e)}")
            raise
        
    def get_position_size(self, gf_index):
        """获取建议仓位（优化版）"""
        if abs(gf_index) >= 80:
            return 1.0 if gf_index <= -80 else 0.0  # 极端位置满仓或空仓
        elif abs(gf_index) >= 60:
            return 0.75 if gf_index <= -60 else 0.25  # 较极端位置加减仓
        else:
            # 中性区间动态仓位
            return np.clip(0.5 * (gf_index + 100) / 160, 0.25, 0.75)
            
    def analyze_market_state(self):
        """分析市场状态"""
        try:
            # 获取当前价格信息
            current_price = self.etf_data['Close'].iloc[-1]
            previous_price = self.etf_data['Close'].iloc[-2]
            price_change = ((current_price - previous_price) / previous_price) * 100
            
            # 计算贪恐指数和信号
            gf_index, signal, position, contributions = self.calculate_fear_greed_index()
            
            # 输出分析结果
            print("\n" + "="*50)
            print("市场状态分析报告 V2")
            print("="*50)
            
            print("\n基本信息:")
            print("-" * 40)
            print(f"当前ETF: {self.etf_symbol}")
            print(f"当前价格: ${current_price:.2f}")
            print(f"日涨跌幅: {price_change:+.2f}%")
            
            print("\n情绪指标:")
            print("-" * 40)
            print(f"贪恐指数: {gf_index:.2f}")
            print(f"交易信号: {signal}")
            print(f"建议仓位: {position*100:.0f}%")
            
            print("\n因子贡献分析:")
            print("-" * 40)
            # 按固定顺序显示因子贡献
            factor_names = {
                'spatial': '空间维度',
                'volatility': '波动维度',
                'temporal': '时间维度',
                'volume': '成交量'
            }
            factor_order = ['spatial', 'volatility', 'temporal', 'volume']
            for factor in factor_order:
                if factor in contributions:
                    print(f"{factor_names[factor]:10}: {contributions[factor]:+.2f}")
                else:
                    print(f"{factor_names[factor]:10}: 计算失败")
                
            if abs(gf_index) > self.params['extreme_threshold']:
                print("\n⚠️ 警告：市场情绪处于极端状态")
                if gf_index > 0:
                    print("市场过度乐观，建议降低仓位")
                else:
                    print("市场过度悲观，可考虑逐步建仓")
                    
            print("\n" + "="*50)
            sys.stdout.flush()  # 确保输出被立即显示
            
            return gf_index, signal, position, contributions
            
        except Exception as e:
            print(f"分析过程中出现错误: {str(e)}")
            raise
        
    def load_data(self):
        """加载数据并进行质量校验"""
        try:
            # 定义必需的列
            required_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
            
            # 加载ETF数据
            etf_file = os.path.join(self.data_dir, f'{self.etf_symbol}.csv')
            if not os.path.exists(etf_file):
                raise FileNotFoundError(f"未找到ETF数据文件: {etf_file}")
            
            # 读取数据并验证列
            self.etf_data = pd.read_csv(etf_file)
            missing_cols = set(required_cols) - set(self.etf_data.columns)
            if missing_cols:
                raise ValueError(f"数据文件缺少必需的列: {missing_cols}")
            
            # 转换日期并设置索引
            self.etf_data['Date'] = pd.to_datetime(self.etf_data['Date'])
            self.etf_data.set_index('Date', inplace=True)
            
            # 检查数据完整性
            null_counts = self.etf_data[required_cols[1:]].isnull().sum()
            if null_counts.any():
                print("警告：数据存在缺失值:")
                print(null_counts[null_counts > 0])
                # 使用前值填充缺失数据
                self.etf_data = self.etf_data.fillna(method='ffill')
            
            # 检查数据异常值
            for col in ['Open', 'High', 'Low', 'Close']:
                zscore = np.abs((self.etf_data[col] - self.etf_data[col].mean()) / self.etf_data[col].std())
                outliers = zscore > 3
                if outliers.any():
                    print(f"警告：{col}列存在异常值，位置: {self.etf_data.index[outliers].tolist()}")
            
            # 尝试加载VXX数据
            vix_file = os.path.join(self.data_dir, 'VXX.csv')
            if os.path.exists(vix_file):
                self.vix_data = pd.read_csv(vix_file)
                self.vix_data['Date'] = pd.to_datetime(self.vix_data['Date'])
                self.vix_data.set_index('Date', inplace=True)
                
                # 对齐数据日期
                common_dates = self.etf_data.index.intersection(self.vix_data.index)
                self.etf_data = self.etf_data.loc[common_dates]
                self.vix_data = self.vix_data.loc[common_dates]
                print("已加载VXX数据作为波动率指标")
            else:
                print("提示：VXX数据不可用，将使用其他指标进行分析")
            
            # 验证数据时间范围
            date_range = self.etf_data.index.max() - self.etf_data.index.min()
            if date_range.days < 365:
                print("警告：数据时间范围小于一年，可能影响分析准确性")
            
            # 检查数据频率
            time_diff = self.etf_data.index.to_series().diff().value_counts()
            if len(time_diff) > 1:
                print("警告：数据频率不一致，可能存在缺失交易日")
            
            print(f"数据加载完成，时间范围：{self.etf_data.index[0].strftime('%Y-%m-%d')} 到 {self.etf_data.index[-1].strftime('%Y-%m-%d')}")
            print(f"总交易日数：{len(self.etf_data)}")
            
            # 添加基本技术指标
            self._add_technical_indicators()
            
        except Exception as e:
            print(f"数据加载失败: {str(e)}")
            raise
            
    def _add_technical_indicators(self):
        """添加基本技术指标"""
        try:
            df = self.etf_data
            
            # 计算移动平均线
            df['MA20'] = df['Close'].rolling(window=20).mean()
            df['MA50'] = df['Close'].rolling(window=50).mean()
            
            # 计算波动率
            df['Returns'] = df['Close'].pct_change()
            df['Volatility'] = df['Returns'].rolling(window=21).std() * np.sqrt(252)
            
            # 计算RSI
            delta = df['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['RSI'] = 100 - (100 / (1 + rs))
            
            # 计算成交量移动平均
            df['Volume_MA20'] = df['Volume'].rolling(window=20).mean()
            
            self.etf_data = df
            
        except Exception as e:
            print(f"添加技术指标失败: {str(e)}")
            raise
            
    def get_etf_data(self):
        """获取ETF数据"""
        return self.etf_data
        
    def backtest_historical_index(self):
        """对历史数据进行回测分析"""
        try:
            results = []
            df = self.etf_data.copy()
            
            # 初始化结果列
            df['GF_Index'] = np.nan
            df['Signal'] = ''
            df['Position'] = np.nan
            df['Forward_Return_5d'] = df['Close'].pct_change(5).shift(-5)
            df['Forward_Return_10d'] = df['Close'].pct_change(10).shift(-10)
            df['Forward_Return_20d'] = df['Close'].pct_change(20).shift(-20)
            
            print("开始历史数据回测...")
            
            # 从第252个交易日开始计算（需要一年数据作为基础）
            for i in range(252, len(df)):
                historical_data = df.iloc[:i+1].copy()
                
                # 临时替换数据进行计算
                temp_analyzer = ETFAnalyzerV2(self.etf_symbol)
                temp_analyzer.etf_data = historical_data
                temp_analyzer.vix_data = self.vix_data.loc[:historical_data.index[-1]] if self.vix_data is not None else None
                
                # 计算当天的贪恐指数
                try:
                    gf_index, signal, position, _ = temp_analyzer.calculate_fear_greed_index()
                    
                    # 记录结果
                    df.loc[historical_data.index[-1], 'GF_Index'] = gf_index
                    df.loc[historical_data.index[-1], 'Signal'] = signal
                    df.loc[historical_data.index[-1], 'Position'] = position
                    
                except Exception as e:
                    print(f"计算日期 {historical_data.index[-1]} 的指数时出错: {str(e)}")
                
                # 每100天打印一次进度
                if i % 100 == 0:
                    print(f"已完成 {i}/{len(df)} 天的计算")
            
            # 分析结果
            print("\n回测结果分析:")
            print("-" * 40)
            
            # 计算指数分布
            print("\n贪恐指数分布:")
            print(df['GF_Index'].describe())
            
            # 分析信号准确性
            for period, col in [('5天', 'Forward_Return_5d'), 
                              ('10天', 'Forward_Return_10d'),
                              ('20天', 'Forward_Return_20d')]:
                print(f"\n{period}预测准确性:")
                
                # 极端情况下的平均收益
                extreme_fear = df[df['GF_Index'] <= -60][col].mean()
                extreme_greed = df[df['GF_Index'] >= 60][col].mean()
                
                print(f"极度恐慌时期({period}后收益): {extreme_fear*100:.2f}%")
                print(f"极度贪婪时期({period}后收益): {extreme_greed*100:.2f}%")
            
            # 保存回测结果
            output_file = os.path.join(self.data_dir, f'{self.etf_symbol}_backtest.csv')
            df.to_csv(output_file)
            print(f"\n回测结果已保存至: {output_file}")
            
            return df
            
        except Exception as e:
            print(f"回测过程中出现错误: {str(e)}")
            raise 