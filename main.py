from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import MessagesState, StateGraph, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from src.agent.config import AgentConfig
from src.core.bash import Bash
from src.llm.client import create_chat_model
from src.tools.confirming_bash import WrapperBashToolOnConfirm
from src.tools.bash_tool import create_bash_tool


def main(config: AgentConfig):
    # Create the client
    llm = create_chat_model(config)

    # Create the tool
    bash = Bash(config)
    confirming_bash = WrapperBashToolOnConfirm(bash)
    bash_tool = create_bash_tool(confirming_bash.exec_bash_command)

    # Create the memory
    memory = MemorySaver()
 
    tools = [bash_tool]

    # Prompt with message management (system + conversation history)
    prompt = ChatPromptTemplate.from_messages([
        ("system", config.system_prompt),
        MessagesPlaceholder("messages"),
    ])

    # Agent node: model bound with tools, returns the next AI message
    def call_agent(state: MessagesState):
        chain = prompt | llm.bind_tools(tools)
        ai_message = chain.invoke(state)
        return {"messages": [ai_message]}

    # Wrap runnable in a LangGraph with memory + tool routing
    tool_node = ToolNode(tools)
    workflow = StateGraph(MessagesState)
    workflow.set_entry_point("agent")
    workflow.add_node("agent", call_agent)
    workflow.add_node("tools", tool_node)
    workflow.add_conditional_edges("agent", tools_condition, {"tools": "tools", "end": END, "__end__": END})
    workflow.add_edge("tools", "agent")

    # Compiled graph is our agent with MemorySaver checkpointer
    agent = workflow.compile(checkpointer=memory)

    # Thread config para sessão
    thread_config = {"configurable": {"thread_id": "cli-session"}}

    print(" [INFO] Type 'quit' at any time to exit the agent loop. \n")

    # Create the user/agent interaction loop
    while True:
        user = input(f" ['{bash.cwd}' 🙂] ").strip()

        if user.lower() == "quit":
            print("\n [🤖] Goodbye!\n")
            break
        if not user:
            continue

        # Always tell the agent the current working directory
        user += f"\n Current working directory: `{bash.cwd}`"
        print(f"\n [🤖] Thinking...")

        # Run the agent's logic and get the response.
        # Invoke com contexto de thread
        result = agent.invoke(
            {"messages": [("user", user)]},
            config=thread_config,
        )

        messages = result.get("messages", [])
        if messages:
            response = messages[-1].content.strip()
            if response:
                print(f"\n[🤖] {response}")
                print("-" * 80 + "\n")


if __name__ == "__main__":
    config = AgentConfig()
    main(config)
