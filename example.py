#!/usr/bin/env python3
"""
Example script demonstrating the Multi-Agent AI System
This script shows how to use the system programmatically
"""

import asyncio
import os
from world import MultiAgentSystem


async def example_usage():
    """Example of using the Multi-Agent System"""
    
    # Check for API key
    if not os.getenv('GEMINI_API_KEY'):
        print("Please set GEMINI_API_KEY environment variable")
        return
    
    # Initialize system
    system = MultiAgentSystem()
    system.running = True
    
    try:
        print("🚀 Starting Multi-Agent System...")
        await system.initialize()
        
        # Create agents
        print("🤖 Creating agents...")
        await system.create_agents(4)
        
        # List agents
        agents = await system.list_agents()
        print(f"Active agents: {agents}")
        
        # Example 1: Chat with individual agent
        print("\n📝 Example 1: Individual Agent Chat")
        print("-" * 40)
        response = await system.chat_with_agent("agent1", "What's an innovative business idea for healthcare?")
        print(f"Agent1 Response: {response}")
        
        # Example 2: Playground mode
        print("\n🎯 Example 2: Playground Mode")
        print("-" * 40)
        playground_response = await system.playground_mode(
            "How can AI be used to improve education in developing countries?"
        )
        print(f"Collaborative Response: {playground_response}")
        
        # Example 3: Multiple individual chats
        print("\n💬 Example 3: Multiple Agent Perspectives")
        print("-" * 40)
        query = "What are the biggest challenges in sustainable technology?"
        
        for agent_name in agents:
            response = await system.chat_with_agent(agent_name, query)
            print(f"\n{agent_name}: {response}")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        await system.stop()


if __name__ == "__main__":
    asyncio.run(example_usage())
