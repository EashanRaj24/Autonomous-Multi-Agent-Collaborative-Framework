
import pywhatkit
import time
from datetime import datetime

class WhatsAppSender:
    """Handles sending messages via WhatsApp Web using pywhatkit"""
    
    @staticmethod
    def send_message(message: str, phone_number: str) -> bool:
        """
        Send a message to a WhatsApp number.
        
        Args:
            message (str): The message content to send
            phone_number (str): The recipient's phone number with country code (e.g., "+1234567890")
            
        Returns:
            bool: True if sent successfully (scheduled), False otherwise.
        """
        if not phone_number or not phone_number.startswith("+"):
            print("Error: Phone number must start with '+' and include country code.")
            return False
            
        print(f"Executing WhatsApp send to {phone_number}...")
        try:
            # Get current time to schedule "instantly" (pywhatkit needs a future time)
            # Actually pywhatkit has sendwhatmsg_instantly which is easier
            
            # Note: pywhatkit.sendwhatmsg_instantly opens the browser. 
            # wait_time is time to wait for tab to open. 
            # tab_close is whether to close the tab after sending.
            
            pywhatkit.sendwhatmsg_instantly(
                phone_no=phone_number, 
                message=message, 
                wait_time=15, 
                tab_close=True, 
                close_time=5
            )
            print("Message scheduled/sent successfully via WhatsApp Web.")
            return True
            
        except Exception as e:
            print(f"Error sending WhatsApp message: {e}")
            return False
