import pandas as pd
import os
import time
from datetime import datetime, timedelta
from typing import Optional, Tuple
import requests

class ETFCrawler:
    def __init__(self):
        # 使用免费的API key，每月5000次免费调用
        self.api_key = 'kamPbzB2fLpiPJw7tjNdHU70VYvI50H3'
        self.base_url = 'https://api.polygon.io/v2'
        self.data_dir = 'data'
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            
    def _get_local_data_info(self, symbol: str) -> Tuple[Optional[pd.DataFrame], Optional[datetime]]:
        """获取本地数据信息
        
        Args:
            symbol: ETF代码
            
        Returns:
            Tuple[Optional[pd.DataFrame], Optional[datetime]]: (本地数据, 最新数据日期)
        """
        csv_path = os.path.join(self.data_dir, f'{symbol}.csv')
        if not os.path.exists(csv_path):
            return None, None
            
        try:
            df = pd.read_csv(csv_path, index_col='Date', parse_dates=True)
            if df.empty:
                return None, None
            return df, df.index.max()
        except Exception as e:
            print(f"读取本地数据出错: {str(e)}")
            return None, None
            
    def _merge_data(self, old_df: Optional[pd.DataFrame], new_df: pd.DataFrame) -> pd.DataFrame:
        """合并新旧数据
        
        Args:
            old_df: 旧数据
            new_df: 新数据
            
        Returns:
            pd.DataFrame: 合并后的数据
        """
        if old_df is None:
            return new_df
            
        # 合并数据并删除重复项
        merged_df = pd.concat([old_df, new_df])
        merged_df = merged_df[~merged_df.index.duplicated(keep='last')]
        merged_df.sort_index(inplace=True)
        return merged_df
            
    def get_etf_data(self, symbol: str, lookback_years: int = 3, force_update: bool = False) -> bool:
        """获取ETF历史数据，支持增量更新
        
        Args:
            symbol: ETF代码
            lookback_years: 回溯年数，默认3年
            force_update: 是否强制更新所有数据
            
        Returns:
            bool: 是否成功获取数据
        """
        try:
            print(f'正在获取 {symbol} 的数据...')
            
            # 获取本地数据信息
            local_df, last_date = self._get_local_data_info(symbol)
            
            # 计算时间范围
            end_date = datetime.now()
            if force_update or last_date is None:
                start_date = end_date - timedelta(days=365 * lookback_years)
            else:
                # 从最后一天开始获取，多获取5天以确保数据连续性
                start_date = last_date - timedelta(days=5)
                
            # 如果开始日期晚于结束日期，说明数据已是最新
            if start_date >= end_date:
                print(f'{symbol} 数据已是最新')
                return True
                
            # 构造API请求
            url = f'{self.base_url}/aggs/ticker/{symbol}/range/1/day/{start_date.strftime("%Y-%m-%d")}/{end_date.strftime("%Y-%m-%d")}'
            params = {
                'apiKey': self.api_key,
                'adjusted': 'true',
                'sort': 'asc',
                'limit': 50000
            }
            
            print(f'请求URL: {url}')
            
            # 增加重试机制
            max_retries = 3
            retry_count = 0
            while retry_count < max_retries:
                try:
                    response = requests.get(url, params=params)
                    response.raise_for_status()
                    data = response.json()
                    break
                except requests.exceptions.HTTPError as e:
                    if e.response.status_code == 429:  # Rate limit exceeded
                        retry_count += 1
                        if retry_count < max_retries:
                            print(f"达到速率限制，等待60秒后重试...")
                            time.sleep(60)
                            continue
                    raise e
            
            if 'results' not in data or not data['results']:
                print(f'未找到 {symbol} 的新数据')
                return False
                
            # 转换数据
            results = data['results']
            new_df = pd.DataFrame(results)
            
            # 转换时间戳为日期
            new_df['timestamp'] = pd.to_datetime(new_df['t'], unit='ms')
            
            # 重命名列
            new_df = new_df.rename(columns={
                'o': 'Open',
                'h': 'High',
                'l': 'Low',
                'c': 'Close',
                'v': 'Volume',
                'timestamp': 'Date'
            })
            
            # 选择需要的列并设置索引
            new_df = new_df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
            new_df.set_index('Date', inplace=True)
            
            # 合并新旧数据
            final_df = self._merge_data(local_df, new_df)
            
            # 数据完整性检查
            if not self._check_data_integrity(final_df):
                print(f"警告：{symbol} 数据可能存在缺失")
            
            # 保存到CSV
            csv_path = os.path.join(self.data_dir, f'{symbol}.csv')
            final_df.to_csv(csv_path)
            print(f'{symbol} 数据已保存到 {csv_path}')
            print(f'数据范围: {final_df.index.min()} 到 {final_df.index.max()}')
            print(f'总数据量: {len(final_df)} 天')
            
            # 增加等待时间，避免超过API限制
            time.sleep(20)
            return True
            
        except Exception as e:
            print(f'获取 {symbol} 数据时出错: {str(e)}')
            if hasattr(e, 'response') and e.response is not None:
                print(f'错误详情: {e.response.text}')
            return False
            
    def _check_data_integrity(self, df: pd.DataFrame) -> bool:
        """检查数据完整性
        
        Args:
            df: 数据框
            
        Returns:
            bool: 数据是否完整
        """
        if df.empty:
            return False
            
        # 检查是否有缺失值
        if df.isnull().any().any():
            return False
            
        # 检查日期连续性
        date_range = pd.date_range(start=df.index.min(), end=df.index.max(), freq='B')
        missing_dates = date_range.difference(df.index)
        
        if len(missing_dates) > 0:
            print(f"发现 {len(missing_dates)} 个缺失交易日")
            return False
            
        return True
            
    def get_market_data(self, force_update: bool = False):
        """获取市场整体数据
        
        Args:
            force_update: 是否强制更新所有数据
        """
        try:
            # 获取主要指数ETF数据
            indices = [
                'QQQ',   # 跟踪纳斯达克100指数
                'DIA',   # 跟踪道琼斯工业指数
                'SPY',   # 跟踪标普500指数
                'VXX'    # 跟踪VIX波动率指数
            ]
            print("\n开始获取主要指数ETF数据...")
            for index in indices:
                if not self.get_etf_data(index, force_update=force_update):
                    print(f"获取{index}数据失败")
                time.sleep(20)
                    
            # 获取VIX指数数据
            print("\n开始获取VIX指数数据...")
            if not self.get_etf_data('VIX', lookback_years=3, force_update=force_update):
                print("获取VIX数据失败")
            time.sleep(20)
                    
            # 获取行业ETF数据
            sector_etfs = ['XLK', 'XLF', 'XLE', 'XLV', 'XLI', 'XLP', 'XLY', 'XLB', 'XLU', 'XLRE']
            print("\n开始获取行业ETF数据...")
            for etf in sector_etfs:
                if not self.get_etf_data(etf, force_update=force_update):
                    print(f"获取{etf}数据失败")
                time.sleep(20)
                
        except Exception as e:
            print(f'获取市场数据时出错: {str(e)}')

def main():
    # 要下载的ETF列表
    etfs = ['TMF']  # 先只下载TMF
    
    crawler = ETFCrawler()
    
    # 获取市场整体数据
    print('开始获取市场数据...')
    crawler.get_market_data(force_update=False)  # 默认不强制更新
    
    # 获取目标ETF数据
    print('\n开始获取目标ETF数据...')
    success_count = 0
    for etf in etfs:
        if crawler.get_etf_data(etf, lookback_years=3, force_update=False):
            success_count += 1
            
    print(f'\n下载完成: {success_count}/{len(etfs)} 个ETF数据成功下载')
    
    if success_count == 0:
        print('\n提示：请先注册Polygon.io账号并获取免费API key')
        print('访问 https://polygon.io/dashboard/signup 注册账号')
        print('然后将获取到的API key替换代码中的 REPLACE_WITH_YOUR_API_KEY')

if __name__ == '__main__':
    main() 