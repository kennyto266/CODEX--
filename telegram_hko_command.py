#!/usr/bin/env python3
"""
Telegram Bot /hko 命令的簡化實現
用於顯示未來7天屯門區天氣
"""

import requests
import json
import logging
from datetime import datetime
from typing import Dict, Optional

# 設置日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimpleHKOWeather:
    """簡化的香港天文台天氣API客戶端"""

    def __init__(self):
        self.base_url = "https://data.weather.gov.hk/weatherAPI/opendata/weather.php"
        self.session = requests.Session()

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

    def format_tuenmun_7day(self, forecast_data: Dict) -> str:
        """格式化屯門區未來7天天氣預報"""

        if not forecast_data or 'weatherForecast' not in forecast_data:
            return "無法獲取天氣預報數據"

        try:
            forecast_list = forecast_data['weatherForecast']
            seven_day_forecast = forecast_list[:7]  # 只取前7天

            # 天氣圖標映射
            weather_icons = {
                '晴': '☀️', '多雲': '⛅', '陰': '☁️', '雨': '🌧️', '雷雨': '⛈️',
                '霧': '🌫️', '部分多雲': '🌤️', '大致多雲': '☁️', '炎熱': '🔥'
            }

            message = "🌤️ **屯門區未來7天天氣預報**\n\n"

            # 添加更新時間
            update_time = forecast_data.get('updateTime', '')
            if update_time:
                try:
                    dt = datetime.fromisoformat(update_time.replace('+08:00', ''))
                    formatted_time = dt.strftime('%Y-%m-%d %H:%M')
                    message += f"📅 更新時間: {formatted_time}\n\n"
                except:
                    message += f"📅 更新時間: {update_time}\n\n"

            # 每日預報
            for i, day in enumerate(seven_day_forecast):
                date_str = day.get('forecastDate', '')
                weather = day.get('forecastWeather', '')
                max_temp_data = day.get('forecastMaxtemp', {})
                max_temp = max_temp_data.get('value', 'N/A') if isinstance(max_temp_data, dict) else 'N/A'

                min_temp_data = day.get('forecastMintemp', {})
                min_temp = min_temp_data.get('value', 'N/A') if isinstance(min_temp_data, dict) else 'N/A'

                wind = day.get('forecastWind', '')

                psr = day.get('PSR', '低')
                # 如果PSR是文字描述，轉換為數值
                if psr == '低':
                    psr_num = 10
                elif psr == '中':
                    psr_num = 50
                elif psr == '高':
                    psr_num = 80
                else:
                    psr_num = 30  # 默認值

                # 格式化日期
                if len(date_str) == 8:  # YYYYMMDD
                    try:
                        date_obj = datetime.strptime(date_str, '%Y%m%d')
                        formatted_date = date_obj.strftime('%m月%d日')
                        weekday = ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][date_obj.weekday()]
                    except:
                        formatted_date = date_str
                        weekday = f"第{i+1}天"
                else:
                    formatted_date = date_str
                    weekday = f"第{i+1}天"

                # 選擇天氣圖標
                weather_icon = '🌤️'
                for key, icon in weather_icons.items():
                    if key in weather:
                        weather_icon = icon
                        break

                # 降雨概率圖標
                psr_icon = ''
                if psr_num >= 70:
                    psr_icon = '🌧️'
                elif psr_num >= 40:
                    psr_icon = '🌦️'
                else:
                    psr_icon = '☀️'

                message += f"**{i+1}. {formatted_date} ({weekday})**\n"
                message += f"{weather_icon} {weather}\n"
                message += f"🌡️ {min_temp}°C - {max_temp}°C"

                message += f" {psr_icon} 降雨{psr_num}%"

                message += f"\n💨 {wind}\n\n"

            # 添加概況
            general_situation = forecast_data.get('generalSituation', '')
            if general_situation:
                message += f"📋 **天氣概況**\n{general_situation}\n\n"

            # 添加數據來源
            message += "📌 數據來源: 香港天文台\n⚠️ 預測僅供參考"

            return message

        except Exception as e:
            logger.error(f"格式化天氣預報時發生錯誤: {e}")
            return f"格式化天氣數據時發生錯誤: {str(e)}"

def test_hko_command():
    """測試HKO命令功能"""
    weather = SimpleHKOWeather()

    print("Testing HKO command...")
    forecast = weather.get_nine_day_forecast('tc')

    if forecast:
        print("Successfully got forecast data!")
        formatted = weather.format_tuenmun_7day(forecast)
        print("Formatted weather message:")
        print(formatted[:1000] + "..." if len(formatted) > 1000 else formatted)
    else:
        print("Failed to get forecast data")

if __name__ == "__main__":
    test_hko_command()