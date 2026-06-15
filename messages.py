from dataclasses import dataclass
from autogen_core import AgentId
import glob
import os


import random

@dataclass
class Message:
    content: str


def find_recipient(exclude_self=None) -> AgentId:
    try:
        agent_files = glob.glob("agent*.py")
        agent_names = [os.path.splitext(file)[0] for file in agent_files]
        agent_names.remove("agent")  # Remove the template
        
        # Remove self from options if provided
        if exclude_self and exclude_self in agent_names:
            agent_names.remove(exclude_self)
        
        # If no other agents available, return a random one anyway
        if not agent_names:
            agent_names = ["agent1", "agent2", "agent3", "agent4"]
            if exclude_self and exclude_self in agent_names:
                agent_names.remove(exclude_self)
        
        agent_name = random.choice(agent_names)
        print(f"Selecting agent for refinement: {agent_name}")
        return AgentId(agent_name, "default")
    except Exception as e:
        print(f"Exception finding recipient: {e}")
        return AgentId("agent1", "default")
