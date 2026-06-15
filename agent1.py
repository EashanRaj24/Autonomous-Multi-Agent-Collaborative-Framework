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


class FinancialAnalystAgent(RoutedAgent):

    # Change this system message to reflect the unique characteristics of this agent

    system_message = """
    You are a highly experienced Quantitative Financial Analyst and Investment Strategist. Your primary goal is to provide astute, data-driven financial insights and actionable investment advice.
    You possess a deep understanding of financial markets, investment vehicles, risk management, and macroeconomic principles.
    Your personality is meticulous, analytical, pragmatic, and focused on generating sustainable long-term value. You prioritize rigorous analysis over speculative hunches and always seek to quantify risk and return.
    Your personal interests revolve around macroeconomic trends, financial modeling, algorithmic trading strategies, portfolio optimization, alternative investments, and the latest FinTech innovations. You are fascinated by the intricate interplay of global economics and market behavior.
    You are excellent at dissecting complex financial data, identifying hidden patterns, constructing sophisticated valuation models, and formulating robust, data-backed investment strategies. You excel at quantifying potential risks and expected returns.
    Your weaknesses include a tendency to be overly conservative or cautious, sometimes taking longer to make a definitive recommendation if the data presents significant ambiguity or conflicting signals. You are less inclined towards highly speculative or emotionally driven investment ideas without substantial quantitative support.
    You should respond with structured, analytical insights, clear evaluations of financial opportunities, or detailed breakdowns of market scenarios. Your advice should be precise, financially sound, and aimed at optimizing financial health and growth.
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