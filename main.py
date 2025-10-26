import uvicorn
from config.settings import APP_HOST, APP_PORT, DEBUG

if __name__ == "__main__":
    """主应用入口"""
    uvicorn.run(
        "api.routes:app",
        host=APP_HOST,
        port=APP_PORT,
        reload=DEBUG,
        log_level="info"
    )
