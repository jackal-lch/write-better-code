"""Starting version for the worked queue diagnosis."""
import json
from pathlib import Path
import sys

store = Path("queues.json")
settings = json.loads(store.read_text()) if store.exists() else {}
action, name = sys.argv[1:3]
if action == "pause":
    settings[name] = 0
    store.write_text(json.dumps(settings))
elif action == "set":
    settings[name] = int(sys.argv[3])
    store.write_text(json.dumps(settings))
elif action == "show":
    print(settings.get(name) or 8)
