
import telebot
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class TelegramSender:
    """Handles sending messages via Telegram using pyTelegramBotAPI"""
    
    @staticmethod
    def send_message(message: str) -> bool:
        """
        Send a message to the configured Telegram Chat ID.
        
        Args:
            message (str): The message content to send
            
        Returns:
            bool: True if sent successfully, False otherwise.
        """
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        chat_id = os.getenv('TELEGRAM_CHAT_ID')
        
        if not bot_token or not chat_id:
            print("Error: TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not found in environment variables.")
            return False
            
        print(f"Executing Telegram send to Chat ID {chat_id}...")
        try:
            bot = telebot.TeleBot(bot_token)
            bot.send_message(chat_id, message)
            print("Message sent successfully via Telegram.")
            return True
            
        except Exception as e:
            print(f"Error sending Telegram message: {e}")
            return False
