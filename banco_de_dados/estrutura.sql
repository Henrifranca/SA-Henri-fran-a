-- Criação da tabela de Pacientes
CREATE TABLE IF NOT EXISTS pacientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(100) NOT NULL,
    cpf VARCHAR(20) UNIQUE NOT NULL,
    idade INTEGER NOT NULL,
    doenca TEXT
);

-- Criação da tabela de Médicos
CREATE TABLE IF NOT EXISTS medicos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(100) NOT NULL,
    crm VARCHAR(20) UNIQUE NOT NULL,
    especialidade VARCHAR(50) NOT NULL
);

-- Criação da tabela de Exames (com Chave Estrangeira / FK ligada aos Pacientes)
CREATE TABLE IF NOT EXISTS exames (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_exame VARCHAR(100) NOT NULL,
    paciente_id INTEGER NOT NULL,
    FOREIGN KEY (paciente_id) REFERENCES pacientes (id) ON DELETE CASCADE
);

-- Criação da tabela de Registros de Ajuda / Triagem
CREATE TABLE IF NOT EXISTS registros_ajuda (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    descricao TEXT NOT NULL,
    data_criacao DATETIME NOT NULL
);