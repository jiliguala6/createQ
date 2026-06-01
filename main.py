import time
from logger import logger
from monitor import monitor
import threading
import os
from dotenv import load_dotenv

def setup_environment():
    """设置环境变量"""
    load_dotenv()
    
    # 创建必要的目录
    for dir_name in ['logs', 'data', 'backups']:
        if not os.path.exists(dir_name):
            os.makedirs(dir_name)
            logger.info(f"创建目录: {dir_name}")

def start_monitoring():
    """启动监控系统"""
    logger.info("启动系统监控...")
    monitor_thread = threading.Thread(target=monitor.monitor, args=(60,))
    monitor_thread.daemon = True
    monitor_thread.start()
    return monitor_thread

def main():
    try:
        # 初始化环境
        setup_environment()
        logger.info("系统初始化完成")
        
        # 启动监控
        monitor_thread = start_monitoring()
        logger.info("监控系统已启动")
        
        # 主程序循环
        while True:
            try:
                # 这里可以添加其他主要功能
                logger.info("系统运行中...")
                time.sleep(300)  # 每5分钟记录一次状态
                
            except KeyboardInterrupt:
                logger.info("收到退出信号，正在关闭系统...")
                break
            except Exception as e:
                logger.error(f"运行时错误: {str(e)}")
                time.sleep(60)  # 发生错误时等待1分钟后继续
                
    except Exception as e:
        logger.error(f"系统启动失败: {str(e)}")
    finally:
        logger.info("系统已关闭")

if __name__ == "__main__":
    main() 