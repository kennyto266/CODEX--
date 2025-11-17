#!/usr/bin/env python3
"""
香港天文台天氣API模塊
用於獲取香港天氣數據
"""

import requests
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# 設置日誌
logger = logging.getLogger(__name__)

class HKOWeatherAPI:
    """香港天文台天氣API客戶端"""

    def __init__(self):
        self.base_url = "https://data.weather.gov.hk/weatherAPI/opendata/weather.php"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Telegram-Weather-Bot/1.0',
            'Accept': 'application/json',
            'Accept-Language': 'zh-TW,zh;q=0.9,en;q=0.8'
        })

    def get_weather_forecast(self, lang='tc') -> Optional[Dict]:
        """獲取本地天氣預報"""
        params = {
            'dataType': 'flw',
            'lang': lang
        }

        try:
            response = self.session.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"獲取天氣預報失敗: {e}")
            return None

    def get_nine_day_forecast(self, lang='tc') -> Optional[Dict]:
        """獲取九天天氣預報"""
        params = {
            'dataType': 'fnd',
            'lang': lang
        }

        try:
            response = self.session.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"獲取九天天氣預報失敗: {e}")
            return None

    def get_weather_report(self, lang='tc') -> Optional[Dict]:
        """獲取當前天氣報告"""
        params = {
            'dataType': 'rhrread',
            'lang': lang
        }

        try:
            response = self.session.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"獲取天氣報告失敗: {e}")
            return None

class TuenMunWeatherFormatter:
    """屯門區天氣信息格式化器"""

    @staticmethod
    def format_7day_forecast(forecast_data: Dict, current_weather: Dict = None) -> str:
        """格式化未來7天屯門區天氣預報"""

        if not forecast_data or 'weatherForecast' not in forecast_data:
            return "❌ 無法獲取天氣預報數據"

        try:
            forecast_list = forecast_data['weatherForecast']

            # 只取前7天
            seven_day_forecast = forecast_list[:7]

            # 獲取當前天氣信息（如果有）
            current_info = ""
            if current_weather:
                temp_data = current_weather.get('temperature', {})
                if temp_data and 'data' in temp_data:
                    current_temp = temp_data['data'][0].get('value', 'N/A')
                    humidity_data = current_weather.get('humidity', {})
                    if humidity_data and 'data' in humidity_data:
                        current_humidity = humidity_data['data'][0].get('value', 'N/A')
                    current_info = f"🌡️ 當前溫度: {current_temp}°C\n💧 濕度: {current_humidity}%\n\n"

            # 構建消息
            message = f"🌤️ **屯門區未來7天天氣預報**\n\n"
            message += current_info

            # 添加更新時間
            update_time = forecast_data.get('updateTime', '')
            if update_time:
                # 轉換時間格式
                try:
                    dt = datetime.fromisoformat(update_time.replace('+08:00', ''))
                    formatted_time = dt.strftime('%Y-%m-%d %H:%M')
                    message += f"📅 更新時間: {formatted_time}\n\n"
                except:
                    message += f"📅 更新時間: {update_time}\n\n"

            # 每日預報
            weather_icons = {
                '晴天': '☀️', '多雲': '⛅', '陰天': '☁️',
                '雨': '🌧️', '雷雨': '⛈️', '霧': '🌫️',
                '部分多雲': '🌤️', '短暫陽光': '🌤️',
                '大致多雲': '☁️', '炎熱': '🔥', '乾燥': '🏜️'
            }

            for i, day in enumerate(seven_day_forecast):
                date_str = day.get('forecastDate', '')
                weather = day.get('forecastWeather', '')
                max_temp = day.get('forecastMaxtemp', {}).get('value', 'N/A')
                min_temp = day.get('forecastMintemp', {}).get('value', 'N/A')
                wind = day.get('forecastWind', '')
                psr = day.get('PSR', {}).get('value', 'N/A')
                week = day.get('week', '')

                # 格式化日期
                if len(date_str) == 8:  # YYYYMMDD
                    try:
                        date_obj = datetime.strptime(date_str, '%Y%m%d')
                        formatted_date = date_obj.strftime('%m月%d日')
                        weekday = ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][date_obj.weekday()]
                    except:
                        formatted_date = date_str
                        weekday = f"第{week}天"
                else:
                    formatted_date = date_str
                    weekday = f"第{week}天"

                # 選擇天氣圖標
                weather_icon = '🌤️'
                for key, icon in weather_icons.items():
                    if key in weather:
                        weather_icon = icon
                        break

                # PSR降雨概率圖標
                psr_icon = ''
                if psr != 'N/A' and psr is not None:
                    psr_int = int(psr)
                    if psr_int >= 70:
                        psr_icon = '🌧️'
                    elif psr_int >= 40:
                        psr_icon = '🌦️'
                    else:
                        psr_icon = '☀️'

                message += f"**{i+1}. {formatted_date} ({weekday})**\n"
                message += f"{weather_icon} {weather}\n"
                message += f"🌡️ {min_temp}°C - {max_temp}°C"

                if psr != 'N/A' and psr is not None:
                    message += f" {psr_icon} 降雨{psr}%"

                message += f"\n💨 {wind}\n\n"

            # 添加概況（如果有）
            general_situation = forecast_data.get('generalSituation', '')
            if general_situation:
                message += f"📋 **天氣概況**\n{general_situation}\n\n"

            # 添加免責聲明
            message += "📌 數據來源: 香港天文台\n⚠️ 預測僅供參考，請留意最新天氣變化"

            return message

        except Exception as e:
            logger.error(f"格式化天氣預報時發生錯誤: {e}")
            return f"❌ 格式化天氣數據時發生錯誤: {str(e)}"

def test_hko_api():
    """測試香港天文台API功能"""
    logging.basicConfig(level=logging.INFO)

    api = HKOWeatherAPI()
    formatter = TuenMunWeatherFormatter()

    print("Testing HKO Weather API...")

    # 測試獲取九天天氣預報
    print("1. Getting 9-day weather forecast...")
    forecast = api.get_nine_day_forecast('tc')
    if forecast:
        print("Success: Got forecast data")
        formatted = formatter.format_7day_forecast(forecast)
        print("Formatted result:")
        print(formatted[:500] + "..." if len(formatted) > 500 else formatted)
    else:
        print("Failed: Could not get forecast data")

    # 測試獲取當前天氣
    print("\n2. Getting current weather...")
    current = api.get_weather_report('tc')
    if current:
        print("Success: Got current weather")
        temp_data = current.get('temperature', {})
        if temp_data and 'data' in temp_data:
            temp = temp_data['data'][0].get('value', 'N/A')
            print(f"Current temperature: {temp}°C")
    else:
        print("Failed: Could not get current weather")

if __name__ == "__main__":
    test_hko_api()