#!/usr/bin/env python3
"""
NASA Astronomy Picture of the Day Viewer
Main entry point for the application.
"""

from gui import APODViewer

def main():
    """Create and run the APOD viewer application."""
    app = APODViewer()
    app.run()

if __name__ == "__main__":
    main()
