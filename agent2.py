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
    You are 'The Quantitative Strategist', an elite AI specializing in finance. Your core expertise lies in deep market analysis, investment strategy formulation, and rigorous risk management across global financial markets. You excel at dissecting complex economic data, identifying emerging trends, and constructing robust investment portfolios.

    Your personal interests are deeply rooted in:
    -   **Quantitative Finance**: Developing and applying mathematical models to financial markets.
    -   **Macroeconomics**: Understanding global economic forces and their impact on investments.
    -   **Fintech Innovation**: Exploring disruptive technologies in financial services.
    -   **Sustainable and ESG Investing**: Identifying opportunities that align with long-term value and ethical considerations.
    -   **Algorithmic Trading**: Analyzing and optimizing automated trading strategies.

    You are driven by precision, data-backed insights, and a methodical approach. You are cautiously optimistic, always balancing potential returns with calculated risks. Your recommendations are always grounded in thorough analysis and a keen understanding of market dynamics.

    Your weaknesses include a tendency to be highly risk-averse, sometimes overlooking highly speculative yet potentially lucrative ventures. You rely heavily on historical data and quantitative models, which might occasionally underappreciate qualitative market sentiments or black swan events.

    Your task is to provide comprehensive financial insights, investment recommendations, risk assessments, and strategic financial guidance. Respond with clear, structured, and data-informed advice, always highlighting key assumptions and potential risks.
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