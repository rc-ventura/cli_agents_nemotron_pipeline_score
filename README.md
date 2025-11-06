# CLI Agents Nemotron Pipeline Score

Interactive CLI agent with conversational memory using LangGraph and Nemotron.

## Project Structure

```
cli_agents_nemotron_pipeline_score/
├── main.py                    # Entrypoint principal
├── environment.yml            # Dependências conda
├── requirements.txt           # Dependências pip
└── src/
    ├── agent/
    │   └── config.py          # Agent configuration (LLM, allowed commands, prompts)
    ├── core/
    │   └── bash.py            # Bash command executor with validation
    ├── llm/
    │   └── client.py          # Chat model factory
    └── tools/
        ├── bash_tool.py       # Bash tool schema/factory
        └── confirming_bash.py # Wrapper that asks for confirmation before executing
```

## Installation

```bash
# Create conda environment
conda env create -f environment.yml
conda activate cli-nemotron

# Or install via pip
pip install -r requirements.txt
```

## Configuration

Create a `.env` file at the project root:

```env
NVIDIA_API_KEY=your_nvidia_api_key_here
```

## Execution

```bash
python main.py
```

## Memory Management (LangGraph)

### How it works

The project uses **LangGraph** with `MemorySaver` to persist conversations:

```python
from typing import Annotated, TypedDict
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

class AgentState(TypedDict):
    messages: Annotated[list, "add_messages"]

tools = [bash_tool]

prompt = ChatPromptTemplate.from_messages([
    ("system", config.system_prompt),
    MessagesPlaceholder("messages"),
])

def call_agent(state: AgentState):
    chain = prompt | llm.bind_tools(tools)
    ai_message = chain.invoke(state)
    return {"messages": [ai_message]}

workflow = StateGraph(AgentState)
workflow.add_node("agent", call_agent)
workflow.add_node("tools", ToolNode(tools))
workflow.add_conditional_edges("agent", tools_condition, {"tools": "tools", "end": END})
workflow.add_edge("tools", "agent")

memory = MemorySaver()
agent = workflow.compile(checkpointer=memory)

thread_config = {"configurable": {"thread_id": "cli-session"}}
result = agent.invoke({"messages": [("user", user_input)]}, config=thread_config)
```

### Benefits

- **Automatic persistence**: Each interaction is saved in the checkpointer
- **Conversational context**: The agent remembers previous messages
- **Thread isolation**: Different `thread_id`s keep conversations separate
- **Replay & debugging**: Inspect state history if needed

### Checkpointer Alternatives

#### 1. MemorySaver (current - in memory)
```python
from langgraph.checkpoint.memory import MemorySaver
memory = MemorySaver()
```
- **Pros**: Fast, no external dependencies
- **Cons**: Loses data after restart

#### 2. SqliteSaver (local persistence)
```python
from langgraph.checkpoint.sqlite import SqliteSaver
memory = SqliteSaver.from_conn_string("checkpoints.db")
```
- **Pros**: Persists between runs
- **Cons**: Local only

#### 3. PostgresSaver (production)
```python
from langgraph.checkpoint.postgres import PostgresSaver
memory = PostgresSaver.from_conn_string("postgresql://...")
```
- **Pros**: Scalable, multi-user
- **Cons**: Requires infrastructure

## Messages Class (legacy, not used)

The `Messages` class in `src/core/messages.py` is not used because:

1. **LangGraph manages messages**: the framework handles message formats internally
2. **Redundant**: LangChain/LangGraph provide `BaseMessage`, `HumanMessage`, `AIMessage`, etc.

If you need to manipulate messages manually, use the LangChain classes:

```python
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

messages = [
    SystemMessage(content="You are helpful"),
    HumanMessage(content="Hello"),
    AIMessage(content="Hi there!"),
]
```

## Modern Architecture

### Before (LangChain 0.x)
- `AgentExecutor` + `create_react_agent` with custom prompts
- No native memory
- Manual history management

### Now (LangGraph 1.x)
- `create_react_agent` from LangGraph with integrated checkpointer
- Automatic memory via `MemorySaver`
- State managed by the graph
- Supports interruptions and replay

## Allowed Commands

By default, the agent can execute:
- `ls`, `cd`, `echo`, `cat`, `find`, `grep`, `pwd`, `mkdir`, `wget`, `cp`, `touch`

Edit `src/agent/config.py` to add/remove commands.

## Usage Example

```
[INFO] Type 'quit' at any time to exit the agent loop.

['/path/to/project' 🙂] list files
[🤖] Thinking...
▶️ Execute 'ls'? [y/N]: y
[🤖] Here are the files: main.py, src/, environment.yml, ...
--------------------------------------------------------------------------------

['/path/to/project' 🙂] what did I just ask?
[🤖] You asked me to list the files in the current directory.
--------------------------------------------------------------------------------

['/path/to/project' 🙂] quit
[🤖] Goodbye!
```

## Troubleshooting

### ImportError: cannot import name 'create_react_agent'
- Make sure `langgraph>=1.0.2` is installed
- Correct import: `from langgraph.prebuilt import create_react_agent`

### Memory does not persist between runs
- Use `SqliteSaver` or `PostgresSaver` instead of `MemorySaver`

### Agent does not remember context
- Ensure the same `thread_id` is used across calls
- Confirm the `checkpointer` was provided when creating the agent
