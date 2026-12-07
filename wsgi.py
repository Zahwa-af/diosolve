"""Titik masuk WSGI untuk hosting seperti PythonAnywhere.

Di PythonAnywhere, isi file WSGI dengan:
    import sys
    sys.path.insert(0, "/home/<username>/diosolve")
    from wsgi import application
"""

from app import app as application  # noqa: F401
