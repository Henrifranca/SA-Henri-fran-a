"""
Versão ANTERIOR do sistema (armazenamento em arquivo JSON). Não é importado nem usado pelo app.py atual,
que usa SQLAlchemy + SQLite.
Classe Exame da versão anterior: liga paciente e médico a um exame, com campo de resultado.
"""
class Exame:
    def __init__(self, id_exame, paciente, medico, nome_exame, resultado):
        self.id = id_exame
        self.paciente = paciente
        self.medico = medico
        self.nome_exame = nome_exame
        self.resultado = resultado
