import uvicorn
from config.settings import settings

if __name__ == "__main__":
    """主应用入口"""
    uvicorn.run(
        "api.routes:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug,
        log_level="info"
    )
