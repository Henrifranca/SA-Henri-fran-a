# Devolutiva formativa — B4 da SA

**Estudante:** Henri França  
**Turma:** Rio Negrinho — Tarde  
**Unidade Curricular:** Programação de Aplicativos  
**Projeto:** Sistema hospitalar  
**Atividade:** Banco de dados e operações CRUD  
**Referência da revisão:** 02/12/2026  
**Arquivos analisados:** `app.py`, `services/sistema_hospitalar.py` e `banco_de_dados/estrutura.sql`

## O que você já conseguiu desenvolver

Henri, seu projeto possui duas estratégias de armazenamento.

O serviço hospitalar anterior utiliza JSON, enquanto a aplicação Flask atual utiliza SQLAlchemy integrado ao SQLite.

A utilização do SQLAlchemy é adequada à atividade, pois permite representar as tabelas como objetos Python e manipular os registros por meio de um ORM.

Pontos positivos identificados:

- Configuração de `SQLALCHEMY_DATABASE_URI`.
- Utilização do banco `hospital.db`.
- Desenvolvimento de operações CRUD para pacientes e médicos.
- Utilização de classes para representar entidades.
- Utilização de `db.session.commit()`.
- Tratamento de falhas com `db.session.rollback()`.
- Integração entre o banco e as rotas Flask.

## Comparação com a devolutiva anterior

### 1. Persistência em banco relacional — ATENDIDO NA VERSÃO WEB

O SQLite está integrado à aplicação por meio do SQLAlchemy.

### 2. Separação de responsabilidades — PARCIALMENTE ATENDIDO

O projeto possui modelos e serviços, porém o serviço JSON e a aplicação web ainda podem representar fontes de informação diferentes.

### 3. Documentação das operações — A COMPLEMENTAR

O arquivo `crud.sql` permanece vazio na estrutura analisada.

A utilização de um ORM não elimina a necessidade de compreender as operações SQL executadas.

## O que precisa ser corrigido

### 4. Evitar duas fontes de informações

Um paciente cadastrado pelo serviço JSON pode não aparecer no banco utilizado pela aplicação web.

**Como melhorar:** definir qual versão representa o sistema principal e adaptar os serviços para utilizar a mesma estratégia de armazenamento.

Caso mantenha a versão antiga, identifique-a como demonstração.

### 5. Proteger as rotas de exclusão

As rotas responsáveis por apagar pacientes e médicos não declaram POST ou DELETE nos trechos analisados.

Uma ação de exclusão não deve ser executada simplesmente por acessar um endereço no navegador.

Utilize confirmação, método HTTP adequado, autorização e proteção contra CSRF.

### 6. Preservar os relacionamentos

Antes de excluir pacientes ou médicos, verifique a existência de exames e outros registros associados.

Defina uma política de exclusão ou inativação que preserve as informações necessárias.

Utilize exclusivamente dados fictícios durante a apresentação.

## Testes recomendados

| Teste | Resultado esperado |
|---|---|
| Cadastrar paciente e médico | Os registros ficam disponíveis |
| Alterar informações de paciente | O identificador é preservado |
| Acessar diretamente uma URL de exclusão | A exclusão não ocorre indevidamente |
| Excluir paciente com exame associado | O sistema aplica a regra de integridade |
| Reiniciar a aplicação | Os registros permanecem no SQLite |

## Prioridades para a próxima versão

- [ ] Unificar a estratégia de persistência.
- [ ] Proteger as rotas de exclusão.
- [ ] Documentar a relação entre ORM e SQL.
- [ ] Testar os relacionamentos entre entidades.
- [ ] Demonstrar a execução em ambiente limpo.

## Mensagem final

Henri, você utilizou uma ferramenta diferente do SQL direto, o que é válido e representa uma abordagem utilizada profissionalmente.

Na apresentação, procure explicar o que acontece no banco quando você cria um objeto, modifica um atributo e executa o commit da sessão.

É importante compreender que o ORM facilita o trabalho, mas continua realizando operações em um banco relacional.
