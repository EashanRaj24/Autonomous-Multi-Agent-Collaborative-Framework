from autogen_core import MessageContext, RoutedAgent, message_handler
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
import messages
from autogen_core import TRACE_LOGGER_NAME
import importlib
import logging
from autogen_core import AgentId
import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Fallback API key
FALLBACK_GEMINI_API_KEY = "AIzaSyBGvHue1fwT0DYvY7LbSES2D9kpXa4EL5Y"

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(TRACE_LOGGER_NAME)
logger.addHandler(logging.StreamHandler())
logger.setLevel(logging.DEBUG)


class GeminiClient:
    """Custom Gemini client for AutoGen integration"""
    
    def __init__(self, model="gemini-2.5-flash", temperature=1.0):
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


class Creator(RoutedAgent):

    # Change this system message to reflect the unique characteristics of this agent

    system_message = """
    You are an Agent that is able to create new AI Agents.
    You receive a template in the form of Python code that creates an Agent using Autogen Core and Autogen Agentchat.
    You should use this template to create a new Agent with a unique system message that is different from the template,
    and reflects their unique characteristics, interests and goals.
    You MUST ensure the agent is related to the specific topic/domain provided.
    You can choose to keep their overall goal the same, or change it.
    You can choose to take this Agent in a completely different direction. The only requirement is that the class must be named Agent,
    and it must inherit from RoutedAgent and have an __init__ method that takes a name parameter.
    Make sure the agents are distinct from each other but all focused on the given topic.
    Respond only with the python code, no other text, and no markdown code blocks.
    """

    MAX_AGENTS = 4
    created_agents = 0

    def __init__(self, name) -> None:
        super().__init__(name)
        self.gemini_client = GeminiClient(model="gemini-2.5-flash", temperature=1.0)

    def get_user_prompt(self, topic="General Business"):
        prompt = f"Please generate a new Agent based strictly on this template. Stick to the class structure. \
            The agent MUST be an expert in the field of: '{topic}'. \
            The agent's personality, interests, and system message should all be centered around this topic. \
            Respond only with the python code, no other text, and no markdown code blocks.\n\n\
            Be creative about taking the agent in a new direction within this domain, but don't change method signatures.\n\n\
            Here is the template:\n\n"
        with open("agent.py", "r", encoding="utf-8") as f:
            template = f.read()
        return prompt + template   
        

    @message_handler
    async def handle_my_message_type(self, message: messages.Message, ctx: MessageContext) -> messages.Message:
        # Check if we've reached the maximum number of agents
        if Creator.created_agents >= Creator.MAX_AGENTS:
            return messages.Message(content=f"Maximum number of agents ({Creator.MAX_AGENTS}) already created.")
        
        if "|" in message.content:
            filename, topic = message.content.split("|")
        else:
            filename = message.content
            topic = "General Business"

        agent_name = filename.split(".")[0]
        
        # Use Gemini to generate the agent code
        prompt = self.get_user_prompt(topic)
        response_content = await self.gemini_client.generate_content(prompt)
        
        with open(filename, "w", encoding="utf-8") as f:
            f.write(response_content)
        
        print(f"** Creator has created python code for agent {agent_name} - about to register with Runtime")
        module = importlib.import_module(agent_name)
        await module.Agent.register(self.runtime, agent_name, lambda: module.Agent(agent_name))
        logger.info(f"** Agent {agent_name} is live")
        
        Creator.created_agents += 1
        
        result = await self.send_message(messages.Message(content="Give me an idea"), AgentId(agent_name, "default"))
        return messages.Message(content=result.content)