-- =========================================================================
-- DOCUMENTAÇÃO DE OPERAÇÕES CRUD (SQL PURO x SQLAlchemy ORM)
-- Projeto: MedCore - Sistema Hospitalar (SENAI)
-- =========================================================================

-- 1. INSERT (Inserção de registros)
-- SQL Puro:
INSERT INTO pacientes (nome, cpf, idade, doenca) 
VALUES ('Carlos Alberto', '111.222.333-44', 45, 'Hipertensão');

-- Equivalente no SQLAlchemy (usado no app.py):
-- novo_p = PacienteModel(nome='Carlos Alberto', cpf='111.222.333-44', idade=45, doenca='Hipertensão')
-- db.session.add(novo_p)
-- db.session.commit()


-- 2. SELECT (Consulta de registros)
-- SQL Puro:
SELECT * FROM pacientes WHERE idade > 30;

-- Equivalente no SQLAlchemy:
-- pacientes_filtrados = PacienteModel.query.filter(PacienteModel.idade > 30).all()


-- 3. UPDATE (Atualização de registros)
-- SQL Puro:
UPDATE pacientes 
SET doenca = 'Hipertensão Controlada' 
WHERE cpf = '111.222.333-44';

-- Equivalente no SQLAlchemy:
-- paciente = PacienteModel.query.filter_by(cpf='111.222.333-44').first()
-- paciente.doenca = 'Hipertensão Controlada'
-- db.session.commit()


-- 4. DELETE (Exclusão de registros)
-- SQL Puro:
DELETE FROM pacientes WHERE cpf = '111.222.333-44';

-- Equivalente no SQLAlchemy:
-- paciente = PacienteModel.query.filter_by(cpf='111.222.333-44').first()
-- db.session.delete(paciente)
-- db.session.commit()