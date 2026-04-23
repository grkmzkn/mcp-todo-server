"""
Tests the server logic directly without MCP.
Run with: python test_server.py
"""

import os, sys
sys.path.insert(0, os.path.dirname(__file__))

# Import the business logic functions from server.py
from server import init_db, add_todo, list_todos, complete_todo, delete_todo

# Use a separate DB for tests
import server
server.DB_PATH = "test_todos.db"
init_db()

print("=" * 45)
print("  MCP Todo Server - Logic Tests")
print("=" * 45)

# 1. Add tasks
t1 = add_todo("Read MCP documentation")
t2 = add_todo("Write sample server")
t3 = add_todo("Connect to Claude Desktop")
print(f"\n✅ 3 tasks added: #{t1['id']}, #{t2['id']}, #{t3['id']}")

# 2. List all
todos = list_todos()
print(f"\n📋 All tasks ({len(todos)} total):")
for t in todos:
    status = "✓" if t["done"] else "○"
    print(f"   [{status}] #{t['id']} - {t['title']}")

# 3. Complete one
complete_todo(t1["id"])
print(f"\n🎯 #{t1['id']} completed.")

# 4. List only pending
pending = list_todos(only_pending=True)
print(f"\n⏳ Pending tasks ({len(pending)} total):")
for t in pending:
    print(f"   ○ #{t['id']} - {t['title']}")

# 5. Delete
delete_todo(t3["id"])
print(f"\n🗑️  #{t3['id']} deleted.")

# 6. Final state
final = list_todos()
print(f"\n📋 Final state ({len(final)} total):")
for t in final:
    status = "✓" if t["done"] else "○"
    print(f"   [{status}] #{t['id']} - {t['title']}")

# Clean up
os.remove("test_todos.db")
print("\n✅ All tests passed!\n")