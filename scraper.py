import requests
import time
import requests
import json
import logging
from urllib.parse import urlencode, quote

# --- 配置日志记录 ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class BaiduStockScraper:
    """
    一个可扩展的百度股票信息爬虫。
    设计思想：将配置、数据获取和数据解析分离。
    未来可轻松添加新的数据源（如SinaStockScraper），只需实现相同的接口。
    """

    def __init__(self, config_path: str):
        """
        通过配置文件初始化爬虫。
        :param config_path: JSON配置文件的路径。
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            logging.info("配置加载成功。")
        except FileNotFoundError:
            logging.error(f"配置文件未找到: {config_path}")
            raise
        except json.JSONDecodeError:
            logging.error(f"配置文件格式错误: {config_path}")
            raise
            
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
            "Referer": "https://gushitong.baidu.com/"
        })

    def fetch(self, stock: dict) -> dict:
        """
        根据单个股票信息获取数据。
        :param stock: 包含 'ticker' 和 'name' 的字典。
        :return: API返回的JSON数据。
        """
        base_url = self.config["api"]["endpoint"]
        params = self.config["api"].get("default_params", {}).copy()
        
        # 更新特定股票的参数
        params['query'] = stock['ticker']
        params['code'] = stock['ticker']
        params['stockName'] = quote(stock['name']) # URL编码股票名称

        url = f"{base_url}?{urlencode(params)}"
        
        logging.info(f"正在为 {stock['name']} ({stock['ticker']}) 获取数据, URL: {url}")
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()  # 如果请求失败 (状态码非 2xx)，则抛出异常
            return response.json()
        except requests.exceptions.RequestException as e:
            logging.error(f"为 {stock['name']} 获取数据时发生网络错误: {e}")
            return None

    def parse(self, data: dict, ticker: str) -> dict:
        """
        解析从API获取的原始JSON数据。
        :param data: API返回的原始字典。
        :param ticker: 股票代码，用于在日志中标识。
        :return: 包含关键信息的清洁字典。
        """
        if not data:
            return None
        try:
            # 新的API结构适配
            result_data = data['Result'][0]['DisplayData']['resultData']['tplData']['result']
            cur_price = result_data['cur']['num']
            timezone = result_data['update']['timezone']
            update_time = f"{result_data['update']['text']} ({timezone})"
            # 只保留指定字段
            parsed_data = {
                "股票代码": ticker,
                "当前价格": cur_price,
                "数据更新时间": update_time
            }
            logging.info(f"成功解析 {ticker} 的当前价格数据。")
            return parsed_data
        except (KeyError, IndexError, TypeError) as e:
            logging.error(f"解析 {ticker} 的数据时发生错误，可能API结构已更改: {e}")
            return None

    def run(self):
        """
        执行爬虫的主流程。
        """
        stocks_to_fetch = self.config.get("stocks", [])
        if not stocks_to_fetch:
            logging.warning("配置文件中没有找到要爬取的股票。")
            return

        all_results = []
        for stock in stocks_to_fetch:
            raw_data = self.fetch(stock)
            if raw_data:
                parsed_data = self.parse(raw_data, stock['ticker'])
                if parsed_data:
                    all_results.append(parsed_data)
                    print(json.dumps(parsed_data, indent=2, ensure_ascii=False))
                    self.check_threshold(stock, float(parsed_data["当前价格"]))
        
        return all_results

    def send_alert(self, message: str):
        """
        发送钉钉预警消息，支持多个webhook，每条消息间隔2秒。
        """
        webhooks = self.config.get("dingtalk_webhooks")
        if not webhooks or not isinstance(webhooks, list):
            logging.warning("钉钉Webhooks未配置或不是列表，无法发送预警。")
            return
        headers = {"Content-Type": "application/json"}
        payload = {
            "msgtype": "text",
            "text": {"content": message}
        }
        for idx, webhook in enumerate(webhooks):
            try:
                resp = requests.post(webhook, headers=headers, json=payload, timeout=5)
                if resp.status_code == 200:
                    try:
                        result = resp.json()
                        logging.info(
                            f"钉钉消息发送成功: errcode={result.get('errcode')}, errmsg={result.get('errmsg')}, webhook: {webhook}, 内容: {message}"
                        )
                    except Exception as e:
                        logging.info(f"钉钉消息发送成功，但解析响应JSON失败: {e}，webhook: {webhook}，内容: {message}")
                else:
                    logging.error(f"钉钉消息发送失败，状态码: {resp.status_code}, 响应: {resp.text}, webhook: {webhook}")
            except Exception as e:
                logging.error(f"发送钉钉消息时发生异常: {e}, webhook: {webhook}")
            if idx != len(webhooks) - 1:
                time.sleep(2)

    def check_threshold(self, stock: dict, price: float):
        """
        检查股票当前价格是否触发高于或低于阈值，支持多个阈值。
        高于阈值时，只触发最大的被突破阈值。
        低于阈值时，只触发最小的被突破阈值。
        """
        threshold = stock.get("threshold", {})
        above_values = threshold.get("above")
        below_values = threshold.get("below")

        # 支持单个值和列表
        if above_values is not None:
            if not isinstance(above_values, list):
                above_values = [above_values]
            # 找到所有被突破的阈值
            triggered = [float(v) for v in above_values if price > float(v)]
            if triggered:
                max_trigger = max(triggered)
                msg = f"股票 {stock.get('name', '')}({stock.get('ticker', '')}) 当前价格 {price} 超过阈值 {max_trigger}！"
                for _ in range(5):
                    self.send_alert(msg)
                    time.sleep(1)

        if below_values is not None:
            if not isinstance(below_values, list):
                below_values = [below_values]
            # 找到所有被突破的阈值
            triggered = [float(v) for v in below_values if price < float(v)]
            if triggered:
                min_trigger = min(triggered)
                msg = f"股票 {stock.get('name', '')}({stock.get('ticker', '')}) 当前价格 {price} 低于阈值 {min_trigger}！"
                for _ in range(5):
                    self.send_alert(msg)
                    time.sleep(1)

if __name__ == "__main__":
    # 程序主入口
    config_file_path = './config/config.json'
    scraper = BaiduStockScraper(config_path=config_file_path)
    scraper.run()