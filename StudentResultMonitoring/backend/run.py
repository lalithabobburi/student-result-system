"""
Local development entrypoint. In Docker/Kubernetes, gunicorn runs
`app:create_app()` directly instead of this script (see Dockerfile).
"""

import os
from app import create_app

app = create_app(os.getenv("FLASK_ENV", "development"))

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=app.config.get("DEBUG", False))
