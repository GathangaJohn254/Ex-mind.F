"""
Production WSGI entry point
"""
import os
from app import create_app

env = os.getenv('FLASK_ENV', 'prod')
app = create_app(env)

if __name__ == '__main__':
    app.run()