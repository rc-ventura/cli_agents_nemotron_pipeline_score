# CLI Agents Nemotron Pipeline Score

Agente CLI interativo com memória conversacional usando LangGraph e Nemotron.

## Estrutura do Projeto

```
cli_agents_nemotron_pipeline_score/
├── main.py                    # Entrypoint principal
├── environment.yml            # Dependências conda
├── requirements.txt           # Dependências pip
└── src/
    ├── agent/
    │   └── config.py         # Configuração do agente (LLM, comandos permitidos, prompts)
    ├── core/
    │   └── bash.py           # Executor de comandos bash com validação
    ├── llm/
    │   └── client.py         # Factory para ChatOpenAI
    └── tools/
        ├── bash_tool.py      # Schema da tool bash
        └── confirming_bash.py # Wrapper que pede confirmação antes de executar
```

## Instalação

```bash
# Criar ambiente conda
conda env create -f environment.yml
conda activate cli-nemotron

# Ou instalar via pip
pip install -r requirements.txt
```

## Configuração

Crie um arquivo `.env` na raiz do projeto:

```env
NVIDIA_API_KEY=your_nvidia_api_key_here
```

## Execução

```bash
python main.py
```

## Gerenciamento de Memória (LangGraph)

### Como funciona

O projeto usa **LangGraph 1.x** com grafo baseado em nós e `MemorySaver`:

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

### Benefícios

- **Persistência automática**: Cada interação é salva no checkpointer
- **Contexto conversacional**: O agente lembra de mensagens anteriores
- **Isolamento por thread**: Diferentes `thread_id` mantêm conversas separadas
- **Replay e debugging**: Possível inspecionar histórico de estados

### Alternativas de Checkpointer

#### 1. MemorySaver (atual - em memória)
```python
from langgraph.checkpoint.memory import MemorySaver
memory = MemorySaver()
```
- **Prós**: Rápido, sem dependências externas
- **Contras**: Perde dados ao reiniciar

#### 2. SqliteSaver (persistência local)
```python
from langgraph.checkpoint.sqlite import SqliteSaver
memory = SqliteSaver.from_conn_string("checkpoints.db")
```
- **Prós**: Persiste entre execuções
- **Contras**: Apenas local

#### 3. PostgresSaver (produção)
```python
from langgraph.checkpoint.postgres import PostgresSaver
memory = PostgresSaver.from_conn_string("postgresql://...")
```
- **Prós**: Escalável, multi-usuário
- **Contras**: Requer infraestrutura

## Classe Messages (legada, não utilizada)

A classe `Messages` em `src/core/messages.py` não é utilizada na arquitetura atual, pois:

1. **LangGraph gerencia estado/mensagens** no grafo via `MessagesPlaceholder` e agregação de mensagens.
2. **LangChain/LangGraph** já fornecem `AIMessage`, `HumanMessage`, etc.

Se precisar manipular mensagens manualmente no futuro, prefira as classes do LangChain:

```python
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

messages = [
    SystemMessage(content="You are helpful"),
    HumanMessage(content="Hello"),
    AIMessage(content="Hi there!"),
]
```

## Arquitetura Moderna

### Antes (LangChain 0.x)
- `AgentExecutor` + `create_react_agent` com prompts customizados
- Sem memória nativa
- Gerenciamento manual de histórico

### Agora (LangGraph 1.x)
- Grafo com nós: `agent` (LLM + tools) e `tools` (`ToolNode`)
- Memória automática via `MemorySaver` (checkpointer no `compile`)
- Estado e mensagens gerenciados pelo grafo (`MessagesPlaceholder`)
- Suporte a interrupções e replay

## Comandos Permitidos

Por padrão, o agente pode executar:
- `ls`, `cd`, `echo`, `cat`, `find`, `grep`, `pwd`, `mkdir`, `wget`, `cp`, `touch`

Edite `src/agent/config.py` para adicionar/remover comandos.

## Exemplo de Uso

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

### Erros de versão do LangGraph
- Certifique-se de que `langgraph>=1.0.2` está instalado
- Reinstale dependências se necessário: `pip install -r requirements.txt`

### Memória não persiste entre execuções
- Use `SqliteSaver` ou `PostgresSaver` em vez de `MemorySaver`

### Agente não lembra de contexto
- Verifique se está usando o mesmo `thread_id` nas chamadas
- Confirme que `checkpointer` foi passado ao criar o agente
