"""
Versão ANTERIOR do sistema (armazenamento em arquivo JSON). Não é importado nem usado pelo app.py atual,
que usa SQLAlchemy + SQLite.
Classe Medico da versão anterior: nome e especialidade (sem CRM).
"""
class Medico:
    def __init__(self, id_medico, nome, especialidade):
        self.id = id_medico
        self.nome = nome
        self.especialidade = especialidade
