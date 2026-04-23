# MCP Todo Manager

A simple SQLite-based todo management server built for Claude Desktop (or any MCP-supported client) using Model Context Protocol (MCP).

With this server, you can give Claude natural language commands to create, list, complete, or delete tasks on your local machine.

## 🚀 Features (MCP Tools)

The server provides the following tools to Claude:

- `add_todo`: Adds a new todo list task.
- `list_todos`: Lists the tasks. Can optionally show only pending tasks. (Parameter: `only_pending`)
- `complete_todo`: Marks the task with the specified ID as completed.
- `delete_todo`: Permanently deletes the task with the specified ID.

## 📋 Requirements

- Python 3.10+
- `mcp` library (for Model Context Protocol)

## 🛠️ Installation

1. Clone the repository to your computer:
   ```bash
   git clone <repo-url>
   cd mcp-todo-server
   ```

2. Create and activate a Python virtual environment:
   ```bash
   python -m venv env
   
   # For Windows:
   .\env\Scripts\activate
   # For macOS/Linux:
   source env/bin/activate
   ```

3. Install the required libraries:
   ```bash
   pip install mcp
   ```

## 🔗 Claude Desktop Integration

To use this server in the Claude Desktop application, you need to update its configuration file.

Add the following block to Claude's configuration file (usually `%APPDATA%\Claude\claude_desktop_config.json` on Windows or `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS) using the absolute paths on your local machine:

```json
{
  "mcpServers": {
    "todo-manager": {
      "command": "C:\\Full\\Path\\mcp-todo-server\\env\\Scripts\\python.exe",
      "args": ["C:\\Full\\Path\\mcp-todo-server\\server.py"]
    }
  }
}
```
*(Do not forget to adjust the paths according to the directory where your project is located)*

Then restart Claude Desktop. You can now use your server with prompts like "List my pending tasks" or "Add a task to go grocery shopping"!

## 🧪 Testing

You can run the `test_server.py` file to test the server's tools locally without MCP.
```bash
python test_server.py
```
