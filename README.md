# Multi-Agent AI System

A sophisticated multi-agent AI system built with Microsoft AutoGen that uses Google Gemini for LLM responses. The system creates and manages up to 4 AI agents that can collaborate to provide comprehensive responses.

## Features

- **Gemini Integration**: Uses Google Gemini Pro for all LLM responses
- **Persistent Agents**: Up to 4 agents run continuously and are always available
- **Agent Selection**: Chat with individual agents directly
- **Playground Mode**: All agents collaborate to provide the best possible response
- **Dynamic Agent Creation**: Each agent has unique personality and expertise

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Get Gemini API Key

1. Visit [Google AI Studio](https://ai.google.dev/)
2. Create a new project or use an existing one
3. Generate an API key
4. Set the environment variable:

```bash
# Windows
set GEMINI_API_KEY=your_api_key_here

# Linux/Mac
export GEMINI_API_KEY=your_api_key_here
```

### 3. Run the System

```bash
python world.py
```

## Usage

Once the system starts, you'll see a command-line interface with the following options:

### Commands

- `list` - Show all active agents
- `chat <agent_name>` - Chat with a specific agent
- `playground` - Enter collaborative mode where all agents work together
- `quit` - Exit the system

### Example Session

```
> list
Active agents: agent1, agent2, agent3, agent4

> chat agent1
Message for agent1: What's a good business idea for healthcare?
agent1: [Response from agent1]

> playground
Enter your query for collaborative response: How can AI revolutionize education?
🤖 Collaborative Response: [Synthesized response from all agents]
```

## Architecture

### Components

1. **Agent** (`agent.py`) - Base agent class with Gemini integration
2. **Creator** (`creator.py`) - Agent factory that creates unique agents
3. **Messages** (`messages.py`) - Message handling and routing
4. **World** (`world.py`) - Main system orchestration and user interface

### Agent Personalities

Each agent is created with unique characteristics:
- Different business verticals (Healthcare, Education, Technology, etc.)
- Varied personality traits and expertise areas
- Individual system messages defining their behavior

### Collaboration Flow

In playground mode:
1. User query is sent to all active agents
2. Each agent processes the query independently
3. Responses are collected and synthesized using Gemini
4. Final collaborative response is presented to the user

## Configuration

### Environment Variables

- `GEMINI_API_KEY` - Required. Your Google Gemini API key

### Customization

You can modify agent behavior by editing:
- `agent.py` - Base agent system message and behavior
- `creator.py` - Agent creation prompts and limits
- `world.py` - System configuration and user interface

## Troubleshooting

### Common Issues

1. **API Key Error**: Ensure `GEMINI_API_KEY` is set correctly
2. **Port Conflict**: If port 50051 is in use, modify the port in `world.py`
3. **Agent Creation Failure**: Check that all dependencies are installed

### Logs

The system provides detailed logging for debugging:
- Agent creation and registration
- Message routing and responses
- Error handling and recovery

## License

This project is open source. Please ensure you comply with Google Gemini API terms of service.
