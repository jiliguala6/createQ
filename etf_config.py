"""ETF配置文件"""

# ETF列表配置
ETF_LIST = {
    # 主要指数ETF
    'SPY': '标普500指数ETF',
    'QQQ': '纳斯达克100指数ETF',
    'DIA': '道琼斯工业平均指数ETF',
    'IWM': '罗素2000小盘股指数ETF',
    
    # 科技股杠杆ETF
    'TQQQ': '三倍做多纳斯达克100ETF',  # 最受欢迎的杠杆ETF之一
    'SQQQ': '三倍做空纳斯达克100ETF',  # TQQQ的对应做空
    'SOXL': '三倍做多半导体ETF',      # 半导体，交易最活跃的行业杠杆ETF之一
    'SOXS': '三倍做空半导体ETF',
    
    # 个股杠杆ETF
    'AAPL3': '三倍做多苹果ETF',      # 苹果
    'NVDD': '二倍做多英伟达ETF',     # 英伟达
    'TSLL': '二倍做多特斯拉ETF',     # 特斯拉
    'TSLQ': '二倍做空特斯拉ETF',
    'AMZL': '二倍做多亚马逊ETF',     # 亚马逊
    'MSFU': '二倍做多微软ETF',       # 微软
    
    # 其他热门杠杆ETF
    'UPRO': '三倍做多标普500ETF',    # 大盘杠杆
    'SPXU': '三倍做空标普500ETF',
    'TNA': '三倍做多罗素2000ETF',    # 小盘股杠杆
    'TZA': '三倍做空罗素2000ETF',
    'LABU': '三倍做多生物科技ETF',   # 生物科技，波动较大
    'LABD': '三倍做空生物科技ETF',
    'YINN': '三倍做多FTSE中国50ETF', # 中国股票
    'YANG': '三倍做空FTSE中国50ETF',
    'SVXY': '做空波动率ETF',         # 波动率交易
    'UVXY': '做多波动率ETF',
    
    # 固定收益杠杆ETF
    'TMF': '三倍做多20年期国债ETF',  # 长期国债
    'TMV': '三倍做空20年期国债ETF',
    'TYD': '三倍做多7-10年期国债ETF', # 中期国债
    'TYO': '三倍做空7-10年期国债ETF',
    
    # 行业ETF
    'XLK': '科技行业ETF',
    'XLF': '金融行业ETF',
    'XLE': '能源行业ETF',
    'XLV': '医疗保健行业ETF',
    
    # 行业杠杆ETF
    'FAS': '三倍做多金融ETF',      # 金融行业
    'FAZ': '三倍做空金融ETF',
    'TECL': '三倍做多科技ETF',     # 科技行业
    'TECS': '三倍做空科技ETF',
    'ERX': '三倍做多能源ETF',      # 能源行业
    'ERY': '三倍做空能源ETF',
    
    # 商品类杠杆ETF
    'NUGT': '三倍做多黄金矿业ETF',
    'DUST': '三倍做空黄金矿业ETF',
    'GUSH': '三倍做多油气生产商ETF',
    'DRIP': '三倍做空油气生产商ETF',
    
    # 行业杠杆ETF
    'FNGU': '三倍做多FANG+ETN',    # 科技巨头股票
    'TMF': '三倍做多20年期国债ETF',
    'TMV': '三倍做空20年期国债ETF',
    'UDOW': '三倍做多道琼斯ETF',
    'SDOW': '三倍做空道琼斯ETF',
    'BULZ': '三倍做多MicroSectors大型科技ETN',  # 大型科技股
    'BERZ': '三倍做空MicroSectors大型科技ETN',
    'NRGU': '三倍做多MicroSectors油气ETN',     # 油气公司
    'NRGD': '三倍做空MicroSectors油气ETN',
    'BNKU': '三倍做多MicroSectors银行ETN',     # 银行股
    'BNKD': '三倍做空MicroSectors银行ETN'
} 