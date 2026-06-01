from etf_crawler import ETFCrawler

def main():
    crawler = ETFCrawler()
    print('\n开始下载TMF数据...')
    crawler.get_etf_data('TMF')

if __name__ == '__main__':
    main() 