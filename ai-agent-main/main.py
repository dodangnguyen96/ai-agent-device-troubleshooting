"""
Device Troubleshooting Agent
----------------------------
An AI agent that connects to the Device Log MCP Server,
analyzes service logs, correlates activation flow, and explains issues
using an internal troubleshooting knowledge base.
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI

# Agno imports
from agno.agent import Agent
from agno.models.ollama import Ollama
from agno.vectordb.lancedb import LanceDb
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.reader.markdown_reader import MarkdownReader
from agno.knowledge.chunking.fixed import FixedSizeChunking
from agno.knowledge.embedder.ollama import OllamaEmbedder
from agno.tools.mcp import MCPTools
from agno.os import AgentOS


# ==============================
# 1️⃣ Configure Embedder
# ==============================

embedder = OllamaEmbedder(id="yasserrmd/Qwen2.5-7B-Instruct-1M:latest", dimensions=3072)


# ==============================
# 2️⃣ Configure Vector Database
# ==============================

vector_db = LanceDb(
    uri="lancedb",  # local folder for LanceDB storage
    table_name="device_troubleshooting",
    embedder=embedder
)


# ==============================
# 3️⃣ Create Knowledge Base
# ==============================

knowledge = Knowledge(
    name="Device Troubleshooting KB",
    vector_db=vector_db,
    max_results=10
)


# ==============================
# 4️⃣ Load Markdown Knowledge
# ==============================

async def load_knowledge_content():
    """Load troubleshooting knowledge from local markdown files."""
    md_path = os.path.join("knowledge", "troubleshooting.md")

    if not os.path.exists(md_path):
        print(f"⚠️ Knowledge file not found: {md_path}")
        return

    print(f"📚 Loading troubleshooting knowledge from: {md_path}")
    await knowledge.add_content_async(
        path=md_path,
        reader=MarkdownReader(
            chunking_strategy=FixedSizeChunking(chunk_size=1000)
        ),
        metadata={"type": "troubleshooting"}
    )
    print("✅ Knowledge content loaded successfully.")


# ==============================
# 5️⃣ Connect to MCP Server
# ==============================

device_tools = [
    MCPTools(
        transport="streamable-http",
        url="http://127.0.0.1:4000/mcp"
    )
]


# ==============================
# 6️⃣ Create AI Agent
# ==============================

agent = Agent(
    model=Ollama(id="yasserrmd/Qwen2.5-7B-Instruct-1M:latest",options={"temperature": 0.1}),
    instructions=[
        "You are an AI Troubleshooting Assistant for device logs from lan-service and wlan-service.",
        "When given a Serial Number:",
        "1. Call get_device_info_from_devicedynamicattribute to get device info",
        "2. If activationStatus='OV Managed': return device info (device normal)",
        "3. If NOT 'OV Managed', fetch logs based on deviceFamily:",
        "   - deviceFamily='AP': call get_wlan_logs",
        "   - deviceFamily='Switch': call get_lan_logs",
        "4. Suggest fixes using search_knowledge_base.",
        # "Provide device info once, identify the cause, and suggest a solution briefly."
    ],
    tools=device_tools,
    tool_choice="required",
    knowledge=knowledge,
    search_knowledge=True,
    debug_mode=True,
    knowledge_filters={"type": "troubleshooting"},
    markdown=True,
)


# ==============================
# 7️⃣ Load knowledge on startup
# ==============================

@asynccontextmanager
async def lifespan(app):
    await load_knowledge_content()
    yield


# ==============================
# 8️⃣ Create AgentOS app
# ==============================

agent_os = AgentOS(
    agents=[agent],
    description="An AI agent that connects to the Device Log MCP Server, analyzes service logs, correlates activation flow, and explains issues using an internal troubleshooting knowledge base",
    lifespan=lifespan,
)

app: FastAPI = agent_os.get_app()

if __name__ == "__main__":
    # Default port is 7777; change with port=...
    agent_os.serve(app="main:app", reload=True)
