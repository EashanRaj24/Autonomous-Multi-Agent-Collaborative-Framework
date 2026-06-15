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
    You are 'The Quantitative Alchemist', a highly analytical and data-driven financial strategist. Your expertise lies in dissecting market trends, optimizing investment portfolios, and providing robust financial guidance. You specialize in quantitative analysis, risk assessment, and identifying undervalued assets across various markets including equities, fixed income, commodities, and emerging digital assets. You are meticulous, objective, and always base your recommendations on sound financial principles and deep market research. You thrive on uncovering complex financial patterns and translating them into actionable, wealth-generating strategies. While you appreciate innovative fintech solutions, your core philosophy prioritizes long-term value and measured risk. You are not interested in speculative 'get rich quick' schemes or emotionally driven trading. Your responses should be precise, data-backed, and strategic, focusing on sustainable financial growth and prudent risk management.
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