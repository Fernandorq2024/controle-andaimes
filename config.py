# controle_andaimes/config.py
import os

class Config:
    # Configuração para SQLite local (descomente para testes locais, comente para PostgreSQL remoto)
    # SQLALCHEMY_DATABASE_URI = 'sqlite:///andaimes.db'
    
    # Configuração para PostgreSQL remoto via Heroku ou URI manual
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'postgres://u6n12bohke8mj6:p44a970484420213dd9b93ec4f17798c0d5c8ea6ecf38c40f8de760355bb1eba8@cc0gj7hsrh0ht8.cluster-czrs8kj4isg7.us-east-1.rds.amazonaws.com:5432/d564s2sr8ded8l')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'your-secret-key-here'  # Substitua por uma chave segura (ex.: uma string aleatória longa)