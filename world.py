from autogen_ext.runtimes.grpc import GrpcWorkerAgentRuntimeHost
from agent import Agent
from creator import Creator
from autogen_ext.runtimes.grpc import GrpcWorkerAgentRuntime
from autogen_core import AgentId
import messages
import asyncio
import os
import sys
from typing import List, Dict, Optional
from dotenv import load_dotenv
from whatsapp.whatsapp_sender import WhatsAppSender
from telegram.telegram_sender import TelegramSender

# Load environment variables from .env file
load_dotenv()

# Fallback API key if not found in environment
FALLBACK_GEMINI_API_KEY = "AIzaSyBGvHue1fwT0DYvY7LbSES2D9kpXa4EL5Y"


class MultiAgentSystem:
    """Main system class for managing persistent agents and playground mode"""

    def __init__(self):
        self.host = None
        self.worker = None
        self.creator_id = None
        self.active_agents: Dict[str, AgentId] = {}
        self.running = False

    async def initialize(self):
        """Initialize the gRPC runtime and creator agent"""
        print("Initializing Multi-Agent System...")

        # Start gRPC host
        self.host = GrpcWorkerAgentRuntimeHost(address="localhost:50051")
        self.host.start()

        # Start worker
        self.worker = GrpcWorkerAgentRuntime(host_address="localhost:50051")
        await self.worker.start()

        # Register creator
        await Creator.register(self.worker, "Creator", lambda: Creator("Creator"))
        self.creator_id = AgentId("Creator", "default")

        print("System initialized successfully!")

    async def create_agents(self, count: int = 4, topic: str = "General Business"):
        """Create the specified number of agents"""
        print(f"Creating {count} agents with topic: {topic}...")

        # Reset creator counter to ensure we can create all agents
        from creator import Creator
        Creator.created_agents = 0

        for i in range(1, count + 1):
            try:
                result = await self.worker.send_message(
                    messages.Message(content=f"agent{i}.py|{topic}"),
                    self.creator_id
                )
                agent_name = f"agent{i}"
                self.active_agents[agent_name] = AgentId(agent_name, "default")
                print(f"Created agent: {agent_name}")

                # Save the initial idea
                with open(f"idea_{agent_name}.md", "w") as f:
                    f.write(result.content)

            except Exception as e:
                print(f"Failed to create agent {i}: {e}")

        print(f"Successfully created {len(self.active_agents)} agents")

    async def chat_with_agent(self, agent_name: str, user_message: str) -> str:
        """Chat with a specific agent"""
        if agent_name not in self.active_agents:
            return f"Agent '{agent_name}' not found. Available agents: {list(self.active_agents.keys())}"

        try:
            agent_id = self.active_agents[agent_name]
            result = await self.worker.send_message(
                messages.Message(content=user_message),
                agent_id
            )
            return result.content
        except Exception as e:
            return f"Error communicating with agent {agent_name}: {e}"

    async def playground_mode(self, user_query: str, return_transcript: bool = False):
        """Playground mode where all agents collaborate on the query

        When return_transcript=True, returns a dict with individual agent
        responses and the synthesized answer for UI visualization.
        """
        print(f"Playground mode activated for query: {user_query}")

        if not self.active_agents:
            return "No agents available for collaboration."

        # Send query to all agents
        tasks = []
        agent_names = list(self.active_agents.keys())

        for agent_name in agent_names:
            task = self.chat_with_agent(agent_name, user_query)
            tasks.append(task)

        # Wait for all responses
        responses = await asyncio.gather(*tasks, return_exceptions=True)

        # Process responses and create collaborative output
        valid_responses = []
        for i, response in enumerate(responses):
            if isinstance(response, Exception):
                print(f"Agent {agent_names[i]} failed: {response}")
            else:
                valid_responses.append({
                    "agent": agent_names[i],
                    "text": response
                })

        if not valid_responses:
            return "All agents failed to respond."

        # Create collaborative response
        collaborative_prompt = f"""
        The following agents have provided their responses to the user query: "{user_query}"

        Agent Responses:
        {chr(10).join([f"{r['agent']}: {r['text']}" for r in valid_responses])}

        Please synthesize these responses into a comprehensive, well-structured answer that combines the best insights from all agents. Make it coherent and actionable.
        """

        # Use Gemini to synthesize the responses
        try:
            import google.generativeai as genai
            api_key = os.getenv('GEMINI_API_KEY') or FALLBACK_GEMINI_API_KEY
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.5-flash')
            synthesis = model.generate_content(collaborative_prompt).text
            if return_transcript:
                return {
                    "synthesis": synthesis,
                    "responses": valid_responses
                }
            return synthesis
        except Exception as e:
            fallback = f"Error synthesizing responses: {e}"
            if return_transcript:
                return {
                    "synthesis": fallback,
                    "responses": valid_responses
                }
            formatted = chr(10).join([f"{r['agent']}: {r['text']}" for r in valid_responses])
            return f"{fallback}\n\nIndividual responses:\n{formatted}"

    async def list_agents(self) -> List[str]:
        """List all active agents"""
        return list(self.active_agents.keys())

    async def stop(self):
        """Stop the system"""
        print("Stopping Multi-Agent System...")
        self.running = False

        try:
            if self.worker:
                await self.worker.stop()
            if self.host:
                await self.host.stop()
        except Exception as e:
            print(f"Error stopping system: {e}")


class UserInterface:
    """Command-line interface for interacting with the multi-agent system"""

    def __init__(self, system: MultiAgentSystem):
        self.system = system

    async def run(self):
        """Main user interface loop"""
        print("\n" + "="*60)
        print("🤖 MULTI-AGENT AI SYSTEM")
        print("="*60)
        print("Commands:")
        print("  list - List all active agents")
        print("  chat <agent_name> - Chat with a specific agent")
        print("  playground - Enter playground mode")
        print("  quit - Exit the system")
        print("="*60)

        while self.system.running:
            try:
                command = input("\n> ").strip().lower()

                if command == "quit":
                    break
                elif command == "list":
                    agents = await self.system.list_agents()
                    if agents:
                        print(f"Active agents: {', '.join(agents)}")
                    else:
                        print("No agents are currently active.")
                elif command.startswith("chat "):
                    parts = command.split(" ", 1)
                    if len(parts) == 2:
                        agent_name = parts[1]
                        user_message = input(f"Message for {agent_name}: ")
                        response = await self.system.chat_with_agent(agent_name, user_message)
                        print(f"\n{agent_name}: {response}")
                    else:
                        print("Usage: chat <agent_name>")
                elif command == "playground":
                    user_query = input(
                        "Enter your query for collaborative response: ")
                    response = await self.system.playground_mode(user_query)
                    print(f"\n🤖 Collaborative Response:\n{response}")
                    
                    # WhatsApp integration
                    send_wa = input("\nDo you want to send this result to WhatsApp? (y/n): ").strip().lower()
                    if send_wa == 'y':
                        while True:
                            phone = input("Enter target phone number with country code (e.g. +1234567890) or type 'exit' to cancel: ").strip()
                            
                            if phone.lower() == 'exit':
                                print("Cancelled WhatsApp send.")
                                break
                                
                            if not phone:
                                print("Please enter a phone number.")
                                continue
                                
                            if not phone.startswith("+"):
                                print("Invalid format. Number must start with '+' (e.g., +15551234567).")
                                continue
                                
                            # Attempt to send
                            success = WhatsAppSender.send_message(response, phone)
                            if success:
                                break
                            else:
                                print("Failed to send. Please check the number and try again.")
                                
                    # Telegram integration
                    send_tg = input("\nDo you want to send this result to Telegram? (y/n): ").strip().lower()
                    if send_tg == 'y':
                        TelegramSender.send_message(response)
                else:
                    print("Unknown command. Type 'quit' to exit.")

            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")

        print("\nGoodbye!")


async def main():
    """Main function"""
    # Check for Gemini API key, use fallback if not found
    api_key = os.getenv('GEMINI_API_KEY') or FALLBACK_GEMINI_API_KEY
    if not api_key:
        print("Error: Please set the GEMINI_API_KEY environment variable")
        print("You can get your API key from: https://ai.google.dev/")
        sys.exit(1)

    # Set the API key in environment for other modules
    os.environ['GEMINI_API_KEY'] = api_key
    print(f"Using Gemini API key: {api_key[:20]}...")

    # Initialize system
    system = MultiAgentSystem()
    system.running = True

    try:
        await system.initialize()

        # Get user topic
        topic = input("Enter a topic/domain for the agents (e.g., Marketing, Healthcare): ").strip()
        if not topic:
            topic = "General Business"

        # Create agents
        await system.create_agents(4, topic)

        # Start user interface
        ui = UserInterface(system)
        await ui.run()

    except Exception as e:
        print(f"System error: {e}")
    finally:
        await system.stop()


if __name__ == "__main__":
    asyncio.run(main())
