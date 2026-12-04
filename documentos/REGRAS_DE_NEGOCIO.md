# Regras de negócio do MedCore

Este documento descreve **somente o que existe no código** (`app.py` e `templates/`). Onde uma regra foi confirmada por teste, o ID do teste aparece entre parênteses (veja `ROTEIRO_DE_TESTES.md`). Pontos que parecem regras mas **não** existem estão em "O que o sistema NÃO faz".

## 1. Autenticação

- A tela de login (`/`) pede um **identificador** (texto livre: nome, CPF ou CRM) e um **perfil** (`admin`, `medico` ou `paciente`). Os dois campos são obrigatórios (T09).
- **Não existe senha** e o sistema **não consulta o banco** para autenticar. Quem preencher os dois campos entra (T10).
- O valor de `perfil` não é conferido contra a lista de três perfis: qualquer texto diferente de `paciente` é tratado como perfil interno, com acesso às telas de admin/médico que não exigem `medico` (T11).
- Após o login, os dados ficam na sessão do Flask (cookie assinado pela `secret_key`) e em um objeto `UsuarioLogado` do Flask-Login. Paciente vai para `/painel-paciente`; os demais para `/visao-geral` (T08).
- Todas as rotas, exceto o login, exigem estar logado; quem não está é enviado ao login (T07). O logout limpa a sessão (T12).

## 2. Permissões por perfil

| Rota / ação | admin | medico | paciente |
|---|---|---|---|
| `/visao-geral` | Sim | Sim | Redirecionado a `/painel-paciente` |
| `/painel-paciente` | Recusado ("Acesso restrito a pacientes.") | Recusado | Sim |
| `/pacientes` (listar/cadastrar) | Sim | Sim | Redirecionado, com aviso |
| `/pacientes/editar/<id>` | Sim | Sim | Recusado |
| `/pacientes/apagar/<id>` (POST) | Sim | Sim | Recusado |
| `/medicos` e editar/apagar | **Recusado** (redirecionado com aviso) | Sim | Recusado |
| `/exames` (listar) | Todos os exames | Todos | Só os próprios |
| `/exames` (POST, solicitar) | Sim | Sim | Recusado |
| `/exames/apagar/<id>` (POST) | Sim | Sim | Recusado |
| `/ajuda` | Sim | Sim | **403** (`bloqueio.html`) |
| `/busca` | Sim | Sim | Redirecionado ao login/painel |

Confirmado por T30, T33, T38, T39. As proteções ficam no `app.py` (e os botões também são escondidos nos templates), portanto digitar a URL à mão não contorna a regra.

## 3. Cadastro e armazenamento dos dados

Banco SQLite em `banco de dados/hospital.db`, criado automaticamente por `db.create_all()` (T04). Quatro tabelas:

| Tabela | Campos | Regras do banco |
|---|---|---|
| `pacientes` | `id`, `nome` (100), `cpf` (20), `idade`, `doenca` (texto livre) | `cpf` único; `nome`, `cpf` e `idade` obrigatórios; `doenca` opcional |
| `medicos` | `id`, `nome` (100), `crm` (20), `especialidade` (50) | `crm` único; todos obrigatórios |
| `exames` | `id`, `nome_exame` (100), `paciente_id` | `paciente_id` é chave estrangeira de `pacientes.id`; ambos obrigatórios |
| `registros_ajuda` | `id`, `descricao`, `data_criacao` | `data_criacao` recebe a data/hora UTC atual por padrão |

Os IDs são numéricos, gerados automaticamente e **nunca mudam** em edições (T19).

### Cadastro de paciente (`POST /pacientes`)
1. Nome, CPF e idade obrigatórios (T16).
2. CPF válido = após remover `.` e `-`, restam **exatamente 11 caracteres numéricos** (T14). Não há conferência dos dígitos verificadores.
3. Idade: inteiro de **1 a 120** (T15).
4. Diagnóstico (`doenca`): se o perfil é **médico**, usa o que foi digitado; se é **admin**, grava `Aguardando avaliação médica` (T26).
5. O CPF é gravado **como foi digitado** (com ou sem pontos). Duplicidade só é detectada quando o texto é idêntico (T17); com pontuação diferente passa (T18).

### Cadastro de médico (`POST /medicos`)
Nome, CRM e especialidade obrigatórios; CRM não pode repetir (T27).

### Solicitação de exame (`POST /exames`)
1. Perfil paciente é bloqueado (T33).
2. Nome do exame e CPF do paciente obrigatórios.
3. O paciente é localizado por **igualdade exata** do texto do CPF (T31); se não existir, o exame não é criado (T32).
4. O exame guarda apenas nome e paciente.

## 4. Alterações

- **Paciente:** mesmas validações do cadastro (campos, CPF, idade). Se o novo CPF já pertence a **outro** paciente, é recusado (T20). Só o perfil **médico** altera o diagnóstico (T25).
- **Médico:** nome, CRM e especialidade não podem ficar vazios; se algum vier vazio, nada é gravado (T28). CRM repetido é recusado.
- **Exame:** não há edição.
- Em caso de erro inesperado, a transação é desfeita (`rollback`) e a mensagem técnica do erro aparece na tela.

## 5. Exclusões

- Todas as exclusões aceitam **apenas POST**; abrir a URL no navegador responde 405 e não exclui (T22, T29, T35). Os botões pedem confirmação com `confirm()`.
- **Paciente:** ao excluir, o ORM apaga também os exames dele (`cascade="all, delete-orphan"`); não restam exames órfãos (T23). Não há aviso específico sobre isso nem opção de inativar.
- **Médico:** exclusão simples; médicos não têm relação com outras tabelas.
- **Exame:** exclusão simples.

## 6. Consultas

- **Listagens:** carregam todos os registros (sem paginação).
- **Pesquisa (`/busca?q=`)**: sem diferenciar maiúsculas/minúsculas, procura o texto em nome ou CPF de pacientes; nome, CRM ou especialidade de médicos; nome do exame (T37). Sem termo, devolve a página sem resultados.
- **Portal do paciente / lista de exames do paciente:** o paciente é identificado comparando o texto digitado no login com o **CPF** cadastrado ou com o **ID** do paciente (filtro `LIKE`). Sem correspondência, a lista fica vazia. Ver limitação do curinga `%` (T43).
- **Visão Geral:** contagem de pacientes, médicos, exames e registros de ajuda.

## 7. O que o sistema NÃO faz

- Não valida senha, não cria usuários e não tem cadastro de contas.
- Não cria nem edita registros de **Triagem & Ajuda** (a tela só lista).
- Não associa médico a paciente nem a exame; não guarda resultado ou data do exame.
- Não calcula prioridade/fila de atendimento (isso existia só na versão anterior em JSON: `services/sistema_hospitalar.py`).
- Não possui proteção CSRF, paginação, migrações de banco ou log de auditoria.
