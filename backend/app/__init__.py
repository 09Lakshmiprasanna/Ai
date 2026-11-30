"""Backend package bootstrap.

The trained artifacts and ML helpers live in the repository-level ``ml``
package, one directory above ``backend``. Make it importable regardless of the
process working directory (uvicorn, pytest or Docker).
"""
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
