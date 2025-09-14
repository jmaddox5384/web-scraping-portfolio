#!/bin/bash
echo "Activating scraper environment..."
cd ~/deal-finder-projects
source scraper-env/bin/activate
echo "Ready to scrape! Current directory: $(pwd)"
echo "Python version: $(python --version)"
