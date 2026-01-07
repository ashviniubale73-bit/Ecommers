#!/usr/bin/env python3
"""
Simple startup script for the Commercial Coms e-commerce application
"""

import uvicorn
import sys
import os

def main():
    print("🚀 Starting Commercial Coms E-commerce Application...")
    print("📝 API Documentation will be available at:")
    print("   - Swagger UI: http://localhost:8000/docs")
    print("   - ReDoc: http://localhost:8000/redoc")
    print("⏹️  Press CTRL+C to stop the server")
    print("")
    
    try:
        # Run the application
        uvicorn.run(
            "main:app",
            host="127.0.0.1",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()