import asyncio
import os
import logging
from typing import Dict, Any, Optional, List
from fastmcp import FastMCP
from agents.mcp import MCPServerSse
from mem0 import Memory

logger = logging.getLogger(__name__)
PORT = 9991

# Initialize Mem0 memory
config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "collection_name": "meeting_agent_memory",
            "host": "localhost",
            "port": 6333,
        }
    }
}

# Try to initialize with Qdrant, fall back to in-memory if not available
try:
    memory = Memory.from_config(config)
    logger.info("Initialized Mem0 with Qdrant vector store")
except Exception as e:
    logger.warning(f"Could not connect to Qdrant, using in-memory store: {e}")
    memory = Memory()

# Create FastMCP server
mcp = FastMCP(
    name="Mem0MCPServer",
    version="0.1.0",
    description="MCP server for Mem0 memory management functionality",
)

@mcp.tool(name="add_memory", description="Add a new memory to the system")
async def add_memory(text: str, user_id: str = "default_user", metadata: Optional[str] = None) -> dict:
    """
    Add a new memory to the system.
    
    Args:
        text: The text content to remember
        user_id: User identifier (defaults to 'default_user')
        metadata: Optional metadata as JSON string
    """
    try:
        # Parse metadata if provided
        meta_dict = {}
        if metadata:
            import json
            try:
                meta_dict = json.loads(metadata)
            except json.JSONDecodeError:
                logger.warning(f"Invalid metadata JSON: {metadata}")
        
        # Add memory
        result = memory.add(text, user_id=user_id, metadata=meta_dict)
        
        # Handle Mem0 response format: {'results': [{'id': '...', 'memory': '...', 'event': 'ADD'}]}
        memory_id = "unknown"
        if isinstance(result, dict) and 'results' in result and result['results']:
            memory_id = result['results'][0].get('id', 'unknown')
        elif isinstance(result, dict):
            memory_id = result.get("id", "unknown")
        elif isinstance(result, str):
            memory_id = result
        elif hasattr(result, 'id'):
            memory_id = result.id
        
        return {
            "status": "success",
            "message": "Memory added successfully",
            "memory_id": memory_id,
            "text": text
        }
    except Exception as e:
        logger.error(f"Error adding memory: {e}")
        return {
            "status": "error",
            "message": f"Failed to add memory: {str(e)}"
        }

@mcp.tool(name="search_memories", description="Search for memories using text query")
async def search_memories(query: str, user_id: str = "default_user", limit: int = 10) -> dict:
    """
    Search for memories using a text query.
    
    Args:
        query: The search query
        user_id: User identifier (defaults to 'default_user')
        limit: Maximum number of results to return
    """
    try:
        results = memory.search(query, user_id=user_id, limit=limit)
        
        memories = []
        # Mem0 returns {'results': [...]} format
        if results and isinstance(results, dict) and 'results' in results:
            for result in results['results']:
                if isinstance(result, dict):
                    memories.append({
                        "id": result.get("id", "unknown"),
                        "text": result.get("memory", result.get("text", "")),  # Mem0 uses 'memory' field
                        "score": result.get("score", 0.0),
                        "metadata": result.get("metadata", {})
                    })
                elif isinstance(result, str):
                    memories.append({
                        "id": "unknown",
                        "text": result,
                        "score": 1.0,
                        "metadata": {}
                    })
                elif hasattr(result, '__dict__'):
                    # Handle object-like results
                    memories.append({
                        "id": getattr(result, 'id', 'unknown'),
                        "text": getattr(result, 'text', str(result)),
                        "score": getattr(result, 'score', 1.0),
                        "metadata": getattr(result, 'metadata', {})
                    })
        
        return {
            "status": "success",
            "query": query,
            "count": len(memories),
            "memories": memories
        }
    except Exception as e:
        logger.error(f"Error searching memories: {e}")
        return {
            "status": "error",
            "message": f"Failed to search memories: {str(e)}"
        }

@mcp.tool(name="get_all_memories", description="Get all memories for a user")
async def get_all_memories(user_id: str = "default_user") -> dict:
    """
    Get all memories for a specific user.
    
    Args:
        user_id: User identifier (defaults to 'default_user')
    """
    try:
        results = memory.get_all(user_id=user_id)
        
        memories = []
        # Mem0 returns {'results': [...]} format
        if results and isinstance(results, dict) and 'results' in results:
            for result in results['results']:
                if isinstance(result, dict):
                    memories.append({
                        "id": result.get("id", "unknown"),
                        "text": result.get("memory", result.get("text", "")),  # Mem0 uses 'memory' field
                        "metadata": result.get("metadata", {}),
                        "created_at": result.get("created_at", "")
                    })
                elif isinstance(result, str):
                    memories.append({
                        "id": "unknown",
                        "text": result,
                        "metadata": {},
                        "created_at": ""
                    })
                elif hasattr(result, '__dict__'):
                    # Handle object-like results
                    memories.append({
                        "id": getattr(result, 'id', 'unknown'),
                        "text": getattr(result, 'text', str(result)),
                        "metadata": getattr(result, 'metadata', {}),
                        "created_at": getattr(result, 'created_at', '')
                    })
        
        return {
            "status": "success",
            "user_id": user_id,
            "count": len(memories),
            "memories": memories
        }
    except Exception as e:
        logger.error(f"Error getting all memories: {e}")
        return {
            "status": "error",
            "message": f"Failed to get memories: {str(e)}"
        }

@mcp.tool(name="update_memory", description="Update an existing memory")
async def update_memory(memory_id: str, text: str, user_id: str = "default_user") -> dict:
    """
    Update an existing memory.
    
    Args:
        memory_id: The ID of the memory to update
        text: The new text content
        user_id: User identifier (defaults to 'default_user')
    """
    try:
        result = memory.update(memory_id, text, user_id=user_id)
        
        return {
            "status": "success",
            "message": "Memory updated successfully",
            "memory_id": memory_id,
            "text": text
        }
    except Exception as e:
        logger.error(f"Error updating memory: {e}")
        return {
            "status": "error",
            "message": f"Failed to update memory: {str(e)}"
        }

@mcp.tool(name="delete_memory", description="Delete a memory by ID")
async def delete_memory(memory_id: str, user_id: str = "default_user") -> dict:
    """
    Delete a memory by its ID.
    
    Args:
        memory_id: The ID of the memory to delete
        user_id: User identifier (defaults to 'default_user')
    """
    try:
        memory.delete(memory_id, user_id=user_id)
        
        return {
            "status": "success",
            "message": "Memory deleted successfully",
            "memory_id": memory_id
        }
    except Exception as e:
        logger.error(f"Error deleting memory: {e}")
        return {
            "status": "error",
            "message": f"Failed to delete memory: {str(e)}"
        }

@mcp.tool(name="delete_all_memories", description="Delete all memories for a user")
async def delete_all_memories(user_id: str = "default_user") -> dict:
    """
    Delete all memories for a specific user.
    
    Args:
        user_id: User identifier (defaults to 'default_user')
    """
    try:
        memory.delete_all(user_id=user_id)
        
        return {
            "status": "success",
            "message": f"All memories deleted for user: {user_id}",
            "user_id": user_id
        }
    except Exception as e:
        logger.error(f"Error deleting all memories: {e}")
        return {
            "status": "error",
            "message": f"Failed to delete all memories: {str(e)}"
        }

@mcp.tool(name="get_memory_history", description="Get the history of a specific memory")
async def get_memory_history(memory_id: str, user_id: str = "default_user") -> dict:
    """
    Get the history of changes for a specific memory.
    
    Args:
        memory_id: The ID of the memory
        user_id: User identifier (defaults to 'default_user')
    """
    try:
        history = memory.history(memory_id, user_id=user_id)
        
        return {
            "status": "success",
            "memory_id": memory_id,
            "history": history
        }
    except Exception as e:
        logger.error(f"Error getting memory history: {e}")
        return {
            "status": "error",
            "message": f"Failed to get memory history: {str(e)}"
        }

# Create MCPServerSse instance for the framework
mem0_mcp_server = MCPServerSse(
    params={
        "url": f"http://127.0.0.1:{PORT}/sse",
        "timeout": 8,
        "sse_read_timeout": 100,
    },
    cache_tools_list=True,
    client_session_timeout_seconds=180,
    name="mem0_mcp_server",
)

def main():
    """Start the Mem0 MCP server"""
    loop = asyncio.get_event_loop()
    task = loop.create_task(
        mcp.run_sse_async(
            host='127.0.0.1',
            port=PORT,
            log_level='debug'
        )
    )
    return task 