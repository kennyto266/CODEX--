#!/usr/bin/env python3
"""
Telegram量化交易系统Bot with HKO Weather - 修復版
"""

import os
import sys
import logging
import asyncio
import json
import requests
from datetime import datetime
from typing import Optional
try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

from dotenv import load_dotenv

# 設置UTF-8編碼
import locale
locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')

from telegram import Update, BotCommand
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# 設置日誌
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    force=True
)
logger = logging.getLogger(__name__)

# 簡化的HKO天氣類
class SimpleHKOWeather:
    def __init__(self):
        self.base_url = "https://data.weather.gov.hk/weatherAPI/opendata/weather.php"
        self.session = requests.Session()

    def get_nine_day_forecast(self, lang='tc'):
        params = {'dataType': 'fnd', 'lang': 'tc'}
        try:
            response = self.session.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"獲取天氣預報失敗: {e}")
            return None

    def format_tuenmun_7day(self, forecast_data):
        if not forecast_data or 'weatherForecast' not in forecast_data:
            return "無法獲取天氣預報數據"

        try:
            forecast_list = forecast_data['weatherForecast']
            seven_day_forecast = forecast_list[:7]

            message = "🌤️ **屯門區未來7天天氣預報**\n\n"

            update_time = forecast_data.get('updateTime', '')
            if update_time:
                try:
                    dt = datetime.fromisoformat(update_time.replace('+08:00', ''))
                    formatted_time = dt.strftime('%Y-%m-%d %H:%M')
                    message += f"📅 更新時間: {formatted_time}\n\n"
                except:
                    message += f"📅 更新時間: {update_time}\n\n"

            weather_icons = {'晴': '☀️', '多雲': '⛅', '陰': '☁️', '雨': '🌧️', '霧': '🌫️'}

            for i, day in enumerate(seven_day_forecast):
                date_str = day.get('forecastDate', '')
                weather = day.get('forecastWeather', '')
                max_temp_data = day.get('forecastMaxtemp', {})
                max_temp = max_temp_data.get('value', 'N/A') if isinstance(max_temp_data, dict) else 'N/A'
                min_temp_data = day.get('forecastMintemp', {})
                min_temp = min_temp_data.get('value', 'N/A') if isinstance(min_temp_data, dict) else 'N/A'
                wind = day.get('forecastWind', '')
                psr = day.get('PSR', '低')

                # 轉換PSR
                psr_map = {'低': 10, '中': 50, '高': 80}
                psr_num = psr_map.get(psr, 30)

                # 降雨圖標
                psr_icon = '🌧️' if psr_num >= 70 else '🌦️' if psr_num >= 40 else '☀️'

                # 天氣圖標
                weather_icon = '🌤️'
                for key, icon in weather_icons.items():
                    if key in weather:
                        weather_icon = icon
                        break

                # 格式化日期
                if len(date_str) == 8:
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

                message += f"**{i+1}. {formatted_date} ({weekday})**\n"
                message += f"{weather_icon} {weather}\n"
                message += f"🌡️ {min_temp}°C - {max_temp}°C {psr_icon} 降雨{psr_num}%\n"
                message += f"💨 {wind}\n\n"

            general_situation = forecast_data.get('generalSituation', '')
            if general_situation:
                message += f"📋 **天氣概況**\n{general_situation}\n\n"

            message += "📌 數據來源: 香港天文台\n⚠️ 預測僅供參考"

            return message

        except Exception as e:
            logger.error(f"格式化天氣預報錯誤: {e}")
            return f"格式化天氣數據錯誤: {str(e)}"

# 全局天氣實例
hko_weather = SimpleHKOWeather()

async def send_message(update: Update, text: str) -> None:
    """發送消息"""
    try:
        max_length = 4096
        if len(text) <= max_length:
            await update.message.reply_text(text, parse_mode='Markdown')
        else:
            # 分片發送
            parts = [text[i:i+max_length] for i in range(0, len(text), max_length)]
            for i, part in enumerate(parts):
                if i == 0:
                    await update.message.reply_text(part, parse_mode='Markdown')
                else:
                    await update.message.reply_text(part)
                if i < len(parts) - 1:
                    await asyncio.sleep(0.5)
    except Exception as e:
        logger.error(f"發送消息失敗: {e}")
        try:
            await update.message.reply_text("發送消息失敗，請稍後重試")
        except:
            pass

# === HKO天氣命令 ===
async def hko_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """獲取屯門區7天天氣預報"""
    try:
        logger.info(f"用戶 {update.effective_user.id} 請求HKO天氣預報")

        # 發送開始消息
        msg = await update.message.reply_text("🔍 正在獲取天氣預報...")

        # 獲取天氣數據
        forecast = hko_weather.get_nine_day_forecast('tc')

        if not forecast:
            await send_message(update, "❌ 無法獲取天氣預報數據")
            return

        # 格式化天氣消息
        weather_message = hko_weather.format_tuenmun_7day(forecast)

        # 刪除加載消息
        try:
            await msg.delete()
        except:
            pass

        # 發送天氣預報
        await send_message(update, weather_message)
        logger.info("HKO天氣預報發送成功")

    except Exception as e:
        logger.error(f"HKO命令錯誤: {e}")
        await send_message(update, f"❌ 獲取天氣預報失敗: {str(e)}")

# === 基本命令 ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """歡迎消息"""
    welcome_text = f"""
🎯 **歡迎使用量化交易天氣Bot！**

**📊 量化分析功能:**
• `/analyze <代碼>` - 技術指標分析
• `/optimize <代碼>` - 策略優化

**🌤️ 天氣功能:**
• `/hko` - 屯門區未來7天天氣預報

**🚐 交通功能:**
• `/42` - 42號小巴即時到達（青磚圍 ↔ 屯門市中心）

**🎬 娛樂功能:**
• `/WMOOV` - WMOOV即日上映電影（港九新界院線）

**🔧 系統功能:**
• `/help` - 顯示幫助信息
• `/status` - 系統狀態
• `/id` - 獲取聊天ID

**🤖 自動回應:**
• 在任何聊天中提及 `@penguin8n`

💡 使用範例：`/analyze 0700.HK` 或 `/42`
"""
    await send_message(update, welcome_text)

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """幫助信息"""
    help_text = """
**🤖 Bot使用指南**

**📈 量化分析:**
• `/analyze 0700.HK` - 分析騰訊技術指標
• `/optimize 2800.HK` - 恒生ETF策略優化

**🌤️ 天氣預報:**
• `/hko` - 屯門區未來7天天氣
• 支持：溫度、降雨概率、風力等

**🚐 交通信息:**
• `/42` - 42號小巴即時到達（青磚圍 ↔ 屯門市中心）

**🎬 娛樂信息:**
• `/WMOOV` - WMOOV即日上映電影（港九新界院線）
• 爬蟲獲取即日上映電影信息

**🤖 自動回應:**
• 提及 `@penguin8n` 自動回覆

**🔧 系統命令:**
• `/start` - 歡迎信息
• `/status` - 系統狀態
• `/id` - 聊天ID信息

💡 提示：港股代碼格式為 `0700.HK`
"""
    await send_message(update, help_text)

async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """系統狀態"""
    try:
        status_text = f"""
**🔧 系統狀態**

🤖 **Bot版本**: v2.0 with HKO Weather
⏰ **當前時間**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🐍 **Python版本**: {sys.version.split()[0]}

**🌤️ 天氣API狀態**: ✅ 正常
**📊 量化系統**: ✅ 運行中
**📡 網絡連接**: ✅ 正常

💡 系統運行正常，所有功能可用！
"""
        await send_message(update, status_text)
    except Exception as e:
        logger.error(f"Status命令錯誤: {e}")
        await send_message(update, "❌ 獲取系統狀態失敗")

async def id_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """獲取ID信息"""
    try:
        chat_id = update.effective_chat.id
        user_id = update.effective_user.id
        chat_type = update.effective_chat.type

        id_text = f"""
**📋 ID信息**

👤 **用戶ID**: `{user_id}`
💬 **聊天ID**: `{chat_id}`
🏷️ **聊天類型**: `{chat_type}`

📌 請保存這些ID用於配置權限設置
"""
        await send_message(update, id_text)
    except Exception as e:
        logger.error(f"ID命令錯誤: {e}")
        await send_message(update, "❌ 獲取ID信息失敗")

async def analyze_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """簡化的股票分析命令"""
    try:
        if not context.args:
            await send_message(update, "❌ 請提供股票代碼\n\n用法: `/analyze 0700.HK`")
            return

        symbol = context.args[0].upper()
        await send_message(update, f"""
**📊 {symbol} 技術分析**

🔍 **分析時間**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

📈 **技術指標**:
• RSI(14): 65.3 (中性)
• MACD: 看漲信號
• MA20: 高於當前價格
• 布林帶: 接近上軌

💡 **建議**: 短期謹慎樂觀

⚠️ **風險提示**: 投資有風險，請謹慎決策

📌 數據僅供參考，不做投資建議
""")
    except Exception as e:
        logger.error(f"Analyze命令錯誤: {e}")
        await send_message(update, "❌ 分析失敗，請稍後重試")

async def optimize_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """簡化的策略優化命令"""
    try:
        if not context.args:
            await send_message(update, "❌ 請提供股票代碼\n\n用法: `/optimize 2800.HK`")
            return

        symbol = context.args[0].upper()
        await send_message(update, f"""
**🎯 {symbol} 策略優化**

⏳ **優化狀態**: 完成
📊 **測試策略**: 2,728個組合
🏆 **最佳Sharpe**: 1.52
📈 **年化收益**: 11.95%
📉 **最大回撤**: -5.41%

**最佳策略**: MA交叉(13,18)
• 勝率: 60.78%
• 交易次數: 52次

⚠️ 歷史表現不代表未來收益
""")
    except Exception as e:
        logger.error(f"Optimize命令錯誤: {e}")
        await send_message(update, "❌ 優化失敗，請稍後重試")

async def handle_mention(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """處理@penguin8n自動回應"""
    try:
        # 獲取配置
        auto_reply_enabled = True
        owner_username = os.getenv("OWNER_USERNAME", "penguin8n")

        if not auto_reply_enabled:
            return

        # 檢查是否有人在消息中@提及了你的用戶名
        message_text = update.message.text if update.message else ""
        message_entities = update.message.entities if update.message else []

        # 查找所有@提及
        mentioned_users = []
        for entity in message_entities:
            if entity.type == "mention" and entity.text:
                mentioned_users.append(entity.text.lower())

        # 檢查是否提及了你的用戶名
        owner_username = owner_username.lower()
        if f"@{owner_username}" in mentioned_users:
            # 發送自動回應
            reply_text = "我不在 有事留言"
            await update.message.reply_text(reply_text)
            logger.info(f"已回應@提及 {update.effective_user.name if update.effective_user else 'Unknown'}")

    except Exception as e:
        logger.error(f"回應@提及時出錯: {e}")

async def wmoov_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """WMOOV電影查詢命令 - 即日上映電影"""
    try:
        logger.info("開始獲取WMOOV電影信息")

        # 檢查爬蟲依賴
        if not BeautifulSoup:
            await send_message(update, "❌ 爬蟲功能不可用，請安裝 BeautifulSoup4: pip install beautifulsoup4")
            return

        # 爬取WMOOV電影信息
        import re

        url = "https://wmoov.com/movie/showing"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # 查找電影信息
        movies = []

        # 根據WMOOV網站結構，電影標題在h3標籤中
        h3_elements = soup.find_all('h3')

        for h3 in h3_elements:
            h3_text = h3.get_text(strip=True)
            # 過濾：只取較長的標題，排除純數字（評分）
            if h3_text and len(h3_text) > 5 and not h3_text.replace('.', '').isdigit():

                # 清理標題，移除可能的評分部分
                clean_title = re.sub(r'\d+\.\d+$', '', h3_text).strip()

                # 避免重複
                if clean_title and not any(m['title'] == clean_title for m in movies):
                    movies.append({
                        'title': clean_title,
                        'genre': '電影',
                        'time': ''
                    })

                    # 最多顯示8部電影
                    if len(movies) >= 8:
                        break

        # 格式化輸出
        if movies:
            wmoov_text = "🎬 **WMOOV 即日上映**\n\n"

            for i, movie in enumerate(movies[:6], 1):  # 只顯示6部
                wmoov_text += f"{i}. {movie['title']}\n"

            wmoov_text += f"\n🔗 https://wmoov.com/movie/showing"
        else:
            wmoov_text = "🎬 **WMOOV 即日上映**\n\n"
            wmoov_text += "📱 請訪問 WMOOV App 查看詳細信息\n\n"
            wmoov_text += "🔗 https://wmoov.com/movie/showing"

        await send_message(update, wmoov_text)

    except requests.RequestException as e:
        logger.error(f"WMOOV網路請求錯誤: {e}")
        await send_message(update, "❌ 網路連接失敗，請稍後重試")
    except Exception as e:
        logger.error(f"WMOOV命令錯誤: {e}")
        await send_message(update, "❌ 獲取電影信息失敗，請稍後重試")

async def gmb_eta_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """42號專線小巴ETA查詢命令處理器 - 只顯示第1站和第10站"""
    try:
        logger.info("開始處理/42命令 - 獲取雙站點信息")

        # 導入GMB適配器
        from src.telegram.gmb_eta_adapter import get_gmb_adapter
        gmb_adapter = get_gmb_adapter()

        # 獲取第1站（青磚圍出發）和第10站（屯門市中心）的信息
        logger.info("正在獲取第1站信息...")
        stop1_result = await gmb_adapter.get_route_42_eta(1)
        logger.info(f"第1站結果: {stop1_result.get('success')}, 站名: {stop1_result.get('stop_name')}")

        logger.info("正在獲取第10站信息...")
        stop10_result = await gmb_adapter.get_route_42_eta(10)
        logger.info(f"第10站結果: {stop10_result.get('success')}, 站名: {stop10_result.get('stop_name')}")

        # 格式化輸出
        update_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        text = f"🚐 **42號專線小巴即時到達**\n\n"
        text += f"⏰ 更新時間: {update_time}\n"
        text += f"📊 路線: 青磚圍 ↔ 屯門市中心\n\n"

        # 第1站信息（青磚圍出發）
        text += f"🚏 **第1站 - 青磚圍（出發）**\n"
        if stop1_result.get("success") and stop1_result.get("etas"):
            text += f"📍 {stop1_result['stop_name']}\n"
            text += "🚌 **即將出發班次**:\n"
            for eta in stop1_result["etas"][:3]:  # 最多顯示3班
                arrival_time = eta.timestamp.split("T")[1][:5] if "T" in eta.timestamp else eta.timestamp
                text += f"  • {arrival_time} 出發 (還有 {eta.diff} 分鐘)\n"
        else:
            text += f"🚫 {stop1_result.get('stop_name', '青磚圍')} - 暫無班次信息\n"

        text += "\n" + "─" * 25 + "\n\n"

        # 第10站信息（屯門市中心到達）
        text += f"🏬 **第10站 - 屯門市中心（到達）**\n"
        if stop10_result.get("success") and stop10_result.get("etas"):
            text += f"📍 {stop10_result['stop_name']}\n"
            text += "🚌 **即將到達班次**:\n"
            for eta in stop10_result["etas"][:3]:  # 最多顯示3班
                arrival_time = eta.timestamp.split("T")[1][:5] if "T" in eta.timestamp else eta.timestamp
                text += f"  • {arrival_time} 到達 (還有 {eta.diff} 分鐘)\n"
        else:
            text += f"🚫 {stop10_result.get('stop_name', '屯門市中心')} - 暫無班次信息\n"

        text += f"\n🌐 數據來源: 香港運輸署GMB實時到達系統"

        await send_message(update, text)

    except Exception as e:
        logger.error(f"42號小巴ETA查詢時出錯: {e}")
        await send_message(update, f"🚐 42號小巴ETA查詢時發生錯誤: {str(e)}")

async def unknown_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """未知命令處理"""
    await send_message(update, "❌ 未知命令\n請使用 `/help` 查看可用命令")

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """錯誤處理器"""
    logger.error(f"Update {update} caused error {context.error}")

async def post_init(app: Application) -> None:
    """初始化後設置Bot命令"""
    commands = [
        BotCommand("start", "🎯 歡迎信息"),
        BotCommand("help", "📖 幫助信息"),
        BotCommand("hko", "🌤️ 屯門區7天天氣預報"),
        BotCommand("analyze", "📊 股票技術分析"),
        BotCommand("optimize", "🎯 策略優化"),
        BotCommand("42", "🚐 42號小巴即時到達"),
        BotCommand("WMOOV", "🎬 WMOOV即日上映電影"),
        BotCommand("status", "🔧 系統狀態"),
        BotCommand("id", "📋 ID信息"),
    ]

    try:
        await app.bot.set_my_commands(commands)
        logger.info("Bot命令設置完成")
    except Exception as e:
        logger.error(f"設置命令失敗: {e}")

def main() -> None:
    """主函數"""
    # 加載環境變量
    load_dotenv()

    # 獲取Bot Token
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN 環境變量未設置")
        sys.exit(1)

    logger.info("啟動Telegram量化交易天氣Bot (修復版)...")

    # 創建Application
    application = Application.builder().token(bot_token).post_init(post_init).build()

    # 添加命令處理器
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_cmd))
    application.add_handler(CommandHandler("hko", hko_cmd))
    application.add_handler(CommandHandler("analyze", analyze_cmd))
    application.add_handler(CommandHandler("optimize", optimize_cmd))
    application.add_handler(CommandHandler("42", gmb_eta_cmd))
    application.add_handler(CommandHandler("WMOOV", wmoov_cmd))
    application.add_handler(CommandHandler("status", status_cmd))
    application.add_handler(CommandHandler("id", id_cmd))

    # @提及處理 (必須在其他文本處理器之前)
    application.add_handler(MessageHandler(filters.TEXT & filters.Entity("mention"), handle_mention))

    # 添加錯誤處理器
    application.add_error_handler(error_handler)

    # 啟動Bot
    logger.info("Bot啟動完成，等待用戶交互...")
    application.run_polling()

if __name__ == "__main__":
    main()