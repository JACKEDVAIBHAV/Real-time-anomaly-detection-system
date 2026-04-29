"""
Root launcher for the Detection Server.
Run this from the project root: python run_server.py
"""

import sys
import os
import runpy

# Add server/ and ml/ to sys.path
_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_ROOT, 'server'))
sys.path.insert(0, os.path.join(_ROOT, 'ml'))

# Change to project root so config.yaml is found at relative path
os.chdir(_ROOT)

if __name__ == '__main__':
    runpy.run_path(
        os.path.join(_ROOT, 'server', 'detection_server.py'),
        run_name='__main__'
    )
