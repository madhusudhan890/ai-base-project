"""
main.py
-------
Application entrypoint — intentionally minimal.

All application logic lives under app/.
This file exists solely to:
  1. Expose the `app` object for uvicorn (ASGI server)
  2. Allow direct execution via `python main.py` during development
"""

from app.server import create_app

# ASGI-compatible app object — referenced by uvicorn as "main:app"
app = create_app()

if __name__ == "__main__":
    import uvicorn
    from app.core.config import get_settings

    settings = get_settings()
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level,
    )
