"""
MCP Todo Manager - A simple MCP server example
This server provides Claude with SQLite-based todo management tools.
"""

import sqlite3
import json
from datetime import datetime
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

# ------------------------------------------------------------------
# 1. DATABASE SETUP
# ------------------------------------------------------------------

DB_PATH = "todos.db"

def init_db():
    """Creates the database and table."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            title     TEXT    NOT NULL,
            done      INTEGER NOT NULL DEFAULT 0,
            created   TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def get_conn():
    """Returns a new connection for each operation."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # to access columns by name
    return conn

# ------------------------------------------------------------------
# 2. BUSINESS LOGIC (pure Python functions)
# ------------------------------------------------------------------

def add_todo(title: str) -> dict:
    conn = get_conn()
    cursor = conn.execute(
        "INSERT INTO todos (title, done, created) VALUES (?, 0, ?)",
        (title, datetime.now().isoformat(timespec="seconds"))
    )
    conn.commit()
    todo_id = cursor.lastrowid
    conn.close()
    return {"id": todo_id, "title": title, "done": False}

def list_todos(only_pending: bool = False) -> list[dict]:
    conn = get_conn()
    if only_pending:
        rows = conn.execute(
            "SELECT * FROM todos WHERE done = 0 ORDER BY id"
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM todos ORDER BY id"
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def complete_todo(todo_id: int) -> dict:
    conn = get_conn()
    row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    if row is None:
        conn.close()
        raise ValueError(f"ID {todo_id} not found.")
    conn.execute("UPDATE todos SET done = 1 WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()
    return {"id": todo_id, "title": row["title"], "done": True}

def delete_todo(todo_id: int) -> dict:
    conn = get_conn()
    row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    if row is None:
        conn.close()
        raise ValueError(f"ID {todo_id} not found.")
    conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()
    return {"deleted_id": todo_id, "title": row["title"]}

# ------------------------------------------------------------------
# 3. MCP SERVER
# ------------------------------------------------------------------

init_db()
app = Server("todo-manager")

# --- Tool list ------------------------------------------------------
@app.list_tools()
async def list_tools() -> list[types.Tool]:
    """Defines the tools provided to Claude."""
    return [
        types.Tool(
            name="add_todo",
            description="Adds a new todo list task.",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title / description of the task"
                    }
                },
                "required": ["title"]
            }
        ),
        types.Tool(
            name="list_todos",
            description="Lists the tasks. If only_pending=true, it shows only incomplete tasks.",
            inputSchema={
                "type": "object",
                "properties": {
                    "only_pending": {
                        "type": "boolean",
                        "description": "Show only pending tasks (default: false)",
                        "default": False
                    }
                }
            }
        ),
        types.Tool(
            name="complete_todo",
            description="Marks the task with the specified ID as completed.",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "The ID of the task to complete"
                    }
                },
                "required": ["id"]
            }
        ),
        types.Tool(
            name="delete_todo",
            description="Permanently deletes the task with the specified ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "The ID of the task to delete"
                    }
                },
                "required": ["id"]
            }
        ),
    ]

# --- Tool invocation ------------------------------------------------
@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    """Triggered when Claude calls a tool."""
    try:
        if name == "add_todo":
            result = add_todo(arguments["title"])

        elif name == "list_todos":
            only_pending = arguments.get("only_pending", False)
            result = list_todos(only_pending)

        elif name == "complete_todo":
            result = complete_todo(arguments["id"])

        elif name == "delete_todo":
            result = delete_todo(arguments["id"])

        else:
            raise ValueError(f"Unknown tool: {name}")

        return [types.TextContent(
            type="text",
            text=json.dumps(result, ensure_ascii=False, indent=2)
        )]

    except Exception as e:
        # Pass the error to Claude as text
        return [types.TextContent(
            type="text",
            text=json.dumps({"error": str(e)}, ensure_ascii=False)
        )]

# ------------------------------------------------------------------
# 4. ENTRY POINT
# ------------------------------------------------------------------

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
