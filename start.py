import os
import sys
import uvicorn

if __name__ == "__main__":
    # Ensure backend directory is discoverable
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))
    
    port = int(os.environ.get("PORT", 8000))
    # Launch uvicorn programmatically pointing directly to backend.app.main:app
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=port)
