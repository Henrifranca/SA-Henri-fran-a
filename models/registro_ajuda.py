"""
Versão ANTERIOR do sistema (armazenamento em arquivo JSON). Não é importado nem usado pelo app.py atual,
que usa SQLAlchemy + SQLite.
Classe RegistroAjuda da versão anterior: relato e nível de risco (inteiro).
"""
class RegistroAjuda:
    def __init__(self, relato, nivel_risco):
        self.relato = relato
        self.nivel_risco = int(nivel_risco)
