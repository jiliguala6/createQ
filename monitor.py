import psutil
import time
from datetime import datetime
from logger import logger

class SystemMonitor:
    def __init__(self):
        self.start_time = time.time()
        self.metrics = {
            'cpu_usage': [],
            'memory_usage': [],
            'disk_usage': [],
            'network_io': []
        }
    
    def get_system_metrics(self):
        """获取系统指标"""
        try:
            # CPU使用率
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # 内存使用率
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            
            # 磁盘使用率
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            
            # 网络IO
            net_io = psutil.net_io_counters()
            network_io = {
                'bytes_sent': net_io.bytes_sent,
                'bytes_recv': net_io.bytes_recv
            }
            
            return {
                'timestamp': datetime.now().isoformat(),
                'cpu_usage': cpu_percent,
                'memory_usage': memory_percent,
                'disk_usage': disk_percent,
                'network_io': network_io
            }
        except Exception as e:
            logger.error(f"获取系统指标时出错: {str(e)}")
            return None
    
    def monitor(self, interval=60):
        """持续监控系统"""
        while True:
            try:
                metrics = self.get_system_metrics()
                if metrics:
                    # 记录到日志
                    logger.info(f"系统指标: {metrics}")
                    
                    # 存储指标
                    self.metrics['cpu_usage'].append(metrics['cpu_usage'])
                    self.metrics['memory_usage'].append(metrics['memory_usage'])
                    self.metrics['disk_usage'].append(metrics['disk_usage'])
                    self.metrics['network_io'].append(metrics['network_io'])
                    
                    # 检查是否超过阈值
                    self.check_thresholds(metrics)
                
                time.sleep(interval)
            except Exception as e:
                logger.error(f"监控过程中出错: {str(e)}")
                time.sleep(interval)
    
    def check_thresholds(self, metrics):
        """检查是否超过阈值"""
        thresholds = {
            'cpu_usage': 80,  # CPU使用率超过80%
            'memory_usage': 85,  # 内存使用率超过85%
            'disk_usage': 90  # 磁盘使用率超过90%
        }
        
        for metric, threshold in thresholds.items():
            if metrics[metric] > threshold:
                logger.warning(f"{metric} 超过阈值: {metrics[metric]}% > {threshold}%")
    
    def get_uptime(self):
        """获取系统运行时间"""
        uptime = time.time() - self.start_time
        return uptime

# 创建全局监控实例
monitor = SystemMonitor() 