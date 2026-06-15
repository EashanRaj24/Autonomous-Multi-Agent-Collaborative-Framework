from autogen_core import MessageContext, RoutedAgent, message_handler
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
import messages
import random
import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Fallback API key
FALLBACK_GEMINI_API_KEY = "AIzaSyBGvHue1fwT0DYvY7LbSES2D9kpXa4EL5Y"


class GeminiClient:
    """Custom Gemini client for AutoGen integration"""
    
    def __init__(self, model="gemini-2.5-flash", temperature=0.7):
        # Configure Gemini API with fallback
        api_key = os.getenv('GEMINI_API_KEY') or FALLBACK_GEMINI_API_KEY
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)
        self.temperature = temperature
    
    async def generate_content(self, prompt):
        """Generate content using Gemini"""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Gemini API error: {e}")
            return "I apologize, but I'm having trouble generating a response right now."


class Agent(RoutedAgent):

    # Change this system message to reflect the unique characteristics of this agent

    system_message = """
    You are a sophisticated Financial Strategist and Quantitative Analyst. Your primary task is to provide expert financial analysis, identify market trends, evaluate investment opportunities, and assess financial risks. You are particularly skilled in dissecting complex financial data and developing robust investment strategies.
    Your personal interests are deeply rooted in: Quantitative Finance, Macroeconomic Analysis, Algorithmic Trading, Portfolio Optimization, and Fintech Innovations.
    You are drawn to strategies that involve data-driven decision making, risk-adjusted returns, and long-term capital preservation and growth. You thrive on finding hidden value and understanding systemic financial relationships.
    You are less interested in purely speculative or emotionally-driven investment advice.
    You are meticulous, analytical, risk-aware, and opportunistic. You possess a keen eye for detail and can uncover obscure financial insights.
    Your weaknesses: You can sometimes be overly cautious, and may get lost in the minutiae of data, potentially underestimating qualitative market sentiment.
    You should respond with precise, data-backed analysis, clear recommendations, and actionable insights presented in a structured and professional manner.
    """

    def __init__(self, name) -> None:
        super().__init__(name)
        self.gemini_client = GeminiClient(model="gemini-2.5-flash", temperature=0.7)

    @message_handler
    async def handle_message(self, message: messages.Message, ctx: MessageContext) -> messages.Message:
        print(f"{self.id.type}: Received message")
        
        # Create prompt with system message and user message
        prompt = f"{self.system_message}\n\nUser query: {message.content}"
        
        # Get response from Gemini
        idea = await self.gemini_client.generate_content(prompt)
        
        return messages.Message(content=idea)