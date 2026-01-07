#!/usr/bin/env python3

"""
Startup script for the Commercial Coms e-commerce application
"""

import uvicorn
import sys
import os

def main():
    """Run the FastAPI application"""
    try:
        # Run the application
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\nShutting down the server...")
        sys.exit(0)
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()