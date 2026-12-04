# 🏥 MedCore — Sistema Hospitalar

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-banco%20em%20arquivo-003B57?logo=sqlite&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-D71F00)
![Flask-Login](https://img.shields.io/badge/Flask--Login-perfis%20de%20acesso-6BA81E)

> 🎓 Projeto acadêmico (SENAI — Técnico em Desenvolvimento de Sistemas, *Programação de Aplicativos*, Situação de Aprendizagem nº 1, projeto "Hospital"). Autor: **Henri França**.
> ⚠️ **Use somente dados fictícios.** O sistema não tem proteção adequada para dados reais (veja a [seção 9](#9-limitações-conhecidas)).

---

## 📑 Sumário

1. [Descrição do projeto](#1-descrição-do-projeto)
2. [Dependências do projeto](#2-dependências-do-projeto)
3. [Criação do banco de dados](#3-procedimento-de-criação-do-banco-de-dados)
4. [Ordem de execução dos scripts SQL](#4-ordem-de-execução-dos-scripts-sql)
5. [Configuração das variáveis de ambiente](#5-configuração-das-variáveis-de-ambiente)
6. [Inicialização do Flask](#6-comando-de-inicialização-do-flask)
7. [Guia do usuário](#7-guia-do-usuário-funcionalidades)
8. [Arquitetura e modelo de dados](#8-arquitetura-e-modelo-de-dados)
9. [Limitações conhecidas](#9-limitações-conhecidas)
10. [Testes e documentação adicional](#10-testes-e-documentação-adicional)

---

## 1. Descrição do projeto

Sistema web para cadastrar e consultar **pacientes, médicos e exames** de uma unidade hospitalar fictícia, mostrando a cada tipo de usuário apenas o que ele pode ver e fazer. Foi pensado para três perfis: **administrador**, **médico** e **paciente**.

A aplicação é feita em **Flask** (rotas, validações e telas) e usa **SQLite** como banco de dados, acessado pelo **SQLAlchemy** (ORM). Diferente de sistemas com banco de dados servidor, aqui **não há nada para instalar ou configurar no banco**: o arquivo `hospital.db` é criado automaticamente na primeira execução.

### Estrutura de diretórios

```text
SA-Henri-fran-a/
├── app.py                     # ARQUIVO PRINCIPAL: configuração, modelos, login e rotas
├── requirements.txt           # Dependências Python
├── README.md                  # Este arquivo
├── Comentários.md             # Devolutiva do professor
├── templates/                 # Páginas HTML (Jinja2)
│   ├── base.html              # Layout base
│   ├── login.html
│   ├── index.html             # Visão Geral
│   ├── pacientes.html · editar_paciente.html
│   ├── medicos.html · editar_medico.html
│   ├── exames.html · ajuda.html · busca.html
│   └── painel_paciente.html · bloqueio.html · erro.html
├── static/
│   └── style.css              # Estilos próprios
├── banco de dados/            # (com espaços) criada na 1ª execução; guarda hospital.db
├── banco_de_dados/            # (com sublinhado) scripts SQL de documentação
│   ├── estrutura.sql
│   └── crud.sql
├── tests/
│   └── test_sistema.py        # Testes automatizados
├── documentos/                # Regras de negócio, roteiro de testes, relatório, enunciado da SA
└── models/ · services/ · interface/ · sistema_hospitalar.json
                               # VERSÃO ANTERIOR (JSON) — NÃO usada pelo app.py atual
```

| Arquivo / pasta | Descrição |
|---|---|
| `app.py` | Contém tudo da aplicação: configuração do Flask e do banco, 4 modelos (`PacienteModel`, `MedicoModel`, `ExameModel`, `AjudaModel`), login com Flask-Login e as rotas. |
| `templates/` | 13 páginas HTML renderizadas pelo Flask (Jinja2). |
| `static/style.css` | Estilos próprios do sistema (o visual principal vem do Bootstrap via CDN). |
| `banco de dados/hospital.db` | Banco **realmente usado** pelo app (criado sozinho). |
| `banco_de_dados/estrutura.sql` | Criação das 4 tabelas em SQL puro. **Documentação** — o app não executa esse arquivo. |
| `banco_de_dados/crud.sql` | Exemplos de `INSERT`, `SELECT`, `UPDATE` e `DELETE`, em SQL puro e no equivalente SQLAlchemy. |
| `models/`, `services/`, `interface/` | Versão antiga do projeto (dados em JSON). Mantida apenas como histórico. |

### Como funciona a integração Flask + SQLAlchemy + SQLite

O `app.py` recebe a requisição, confere o login e o perfil, valida os dados e usa o ORM para gravar ou consultar o banco. Cada tabela é uma classe Python; o `db.create_all()` cria as tabelas que ainda não existem ao iniciar o servidor.

Regras importantes que o próprio sistema aplica:

- **Páginas protegidas:** sem login, qualquer página redireciona para a tela de acesso.
- **Permissões por perfil:** cada rota confere o perfil antes de executar (veja a tabela da [seção 7](#7-guia-do-usuário-funcionalidades)).
- **Validações:** CPF com 11 números, idade inteira de 1 a 120, campos obrigatórios, CPF e CRM únicos.
- **Exclusão só por POST:** abrir a URL de exclusão no navegador não apaga nada; o botão pede confirmação.
- **Exclusão em cascata:** ao excluir um paciente, **todos os exames dele são excluídos junto**.
- **Diagnóstico só do médico:** o campo "doença" só é preenchido pelo perfil médico; quando o admin cadastra, grava-se *"Aguardando avaliação médica"*.

---

## 2. Dependências do projeto

- **Python** 3.12 ou superior *(testado em 3.12.3; a versão mínima exata não foi verificada)*
- **SQLite** — já vem junto com o Python, nada para instalar
- **Navegador atual** com internet (o Bootstrap 5.3 e o Font Awesome 6.5 são carregados por CDN; sem internet o visual não carrega)
- **Porta 5000** livre no computador
- Bibliotecas Python (listadas em `requirements.txt`):

```text
Flask>=3.0,<4.0
Flask-Login>=0.6.3
Werkzeug
Flask-SQLAlchemy>=3.1,<4.0
```

### Ambiente virtual e instalação

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Windows (CMD)**

```bat
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
```

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> 💡 Se o PowerShell reclamar de "execução de scripts desabilitada", use o CMD.
> ⚠️ Nunca copie a pasta `.venv` de um computador para outro: cada pessoa deve criar a sua.

---

## 3. Procedimento de criação do banco de dados

### ✅ Não é preciso criar o banco manualmente

Ao iniciar o sistema pela primeira vez (`python app.py`), o código:

1. cria a pasta **`banco de dados/`** (com espaços), se ela não existir;
2. cria o arquivo **`hospital.db`** dentro dela;
3. cria as 4 tabelas, **vazias**: `pacientes`, `medicos`, `exames` e `registros_ajuda`.

Não existem usuários nem dados de exemplo.

### Como "zerar" os dados

Pare o servidor (`Ctrl + C`), apague o arquivo `banco de dados/hospital.db` e inicie de novo. Ele será recriado vazio.

> ⚠️ Se você mudar as classes do `app.py` (por exemplo, adicionar uma coluna), o banco já existente **não é atualizado**: o sistema não tem migrações. Apague o `hospital.db` para recriá-lo.

> ℹ️ A pasta `instance/` pode conter um `hospital.db` de uma execução antiga. O app atual **não usa** esse arquivo.

---

## 4. Ordem de execução dos scripts SQL

### ✅ Para rodar o sistema, **não execute nenhum script SQL**

As tabelas são criadas pelo próprio Flask-SQLAlchemy (`db.create_all()`). Os arquivos da pasta `banco_de_dados/` existem como **documentação** da modelagem e das operações CRUD.

### 📘 Se quiser estudar os scripts (opcional)

Use um banco **separado de teste**, para não mexer no banco real. Ordem:

1. `estrutura.sql` — cria as tabelas;
2. `crud.sql` — executa um exemplo de inserir, consultar, atualizar e excluir.

Com o Python (não precisa instalar nada além dele):

```bash
python -c "import sqlite3; c = sqlite3.connect('teste.db'); c.executescript(open('banco_de_dados/estrutura.sql', encoding='utf-8').read()); c.executescript(open('banco_de_dados/crud.sql', encoding='utf-8').read()); print(c.execute('SELECT COUNT(*) FROM pacientes').fetchone()); c.commit()"
```

Resultado esperado: `(0,)`, porque o `crud.sql` insere o paciente de exemplo e o exclui no final. Depois apague o `teste.db`.

> ℹ️ Diferença conhecida: o `estrutura.sql` usa `AUTOINCREMENT` e `ON DELETE CASCADE`; o banco que o app cria **não** tem esses dois itens (a exclusão em cascata é feita pelo ORM, não pelo banco).

---

## 5. Configuração das variáveis de ambiente

### ✅ Nenhuma variável de ambiente é necessária

O `app.py` **não lê** variáveis de ambiente. As configurações estão escritas no próprio código:

| Configuração | Valor atual no `app.py` | Observação |
|---|---|---|
| `secret_key` | `chave_secreta_hospital_segura` | Usada nas sessões e mensagens `flash`. |
| Banco de dados | `sqlite:///banco de dados/hospital.db` | Caminho montado a partir da pasta do projeto. |
| Porta | `5000` (padrão do Flask) | O código não define outra. |
| Modo | `debug=True` | O servidor reinicia sozinho ao salvar arquivos. |

> 🔐 **Atenção:** a `secret_key` fixa no código serve só para estudo. Em uso real, ela deveria vir de uma variável de ambiente e **nunca** ser publicada no repositório.

---

## 6. Comando de inicialização do Flask

Com o ambiente virtual ativado, **a partir da raiz do projeto**:

```bash
python app.py
```

Como saber que deu certo: o terminal mostra uma linha como `Running on http://127.0.0.1:5000` e **fica ocupado** (não volta ao prompt).

Acesse no navegador: **<http://127.0.0.1:5000>** — deve aparecer a tela **"MedCore Acesso"**.

Para parar o servidor: volte ao terminal e pressione `Ctrl + C`.

> 💡 Se a porta 5000 estiver ocupada, feche o outro programa que a usa ou altere `app.run(debug=True)` no final do `app.py` para `app.run(debug=True, port=5001)`.

---

## 7. Guia do usuário (funcionalidades)

| Página | Rota |
|---|---|
| Login | `/` |
| Visão Geral (admin/médico) | `/visao-geral` |
| Portal do Paciente | `/painel-paciente` |
| Pacientes | `/pacientes` |
| Editar paciente | `/pacientes/editar/<id>` |
| Área Médica | `/medicos` |
| Editar médico | `/medicos/editar/<id>` |
| Exames | `/exames` |
| Triagem & Ajuda | `/ajuda` |
| Pesquisa | `/busca?q=termo` |
| Sair | `/logout` |

### 🔑 Login (`/`)

Não existe senha. Informe um **identificador** (texto livre: nome, CPF ou CRM) e escolha o **perfil**: Administrador, Médico ou Paciente. Os dois campos são obrigatórios.

- **Admin e Médico** vão para a **Visão Geral**.
- **Paciente** vai para o **Portal do Paciente**.

> 💡 No primeiro acesso, entre como **Médico**: só esse perfil cadastra médicos e informa diagnósticos.

### 🔐 O que cada perfil pode fazer

| Função | Administrador | Médico | Paciente |
|---|:-:|:-:|:-:|
| Visão Geral (totais) | ✅ | ✅ | ❌ (vai ao próprio painel) |
| Listar e cadastrar pacientes | ✅ (diagnóstico fica "Aguardando avaliação médica") | ✅ (informa o diagnóstico) | ❌ |
| Editar paciente | ✅ (exceto o diagnóstico) | ✅ (inclusive o diagnóstico) | ❌ |
| Excluir paciente | ✅ | ✅ | ❌ |
| Área Médica (cadastrar, editar e excluir médicos) | ❌ | ✅ | ❌ |
| Ver exames | Todos | Todos | Só os seus |
| Solicitar exame | ✅ | ✅ | ❌ |
| Excluir exame | ✅ | ✅ | ❌ |
| Triagem & Ajuda (consulta) | ✅ | ✅ | ❌ (acesso negado) |
| Pesquisar | ✅ | ✅ | ❌ |

### 📊 Visão Geral (`/visao-geral`)

Painel com os **totais** de pacientes, médicos, exames e registros de ajuda cadastrados.

### 🧑‍🤝‍🧑 Pacientes (`/pacientes`)

- **Cadastrar:** nome, CPF, idade (e diagnóstico, se o perfil for médico).
  - CPF: 11 números, com ou sem pontos e traço, e **não pode se repetir**.
  - Idade: número inteiro de 1 a 120.
- **Editar:** botão **Editar** na tabela. O número de identificação do registro nunca muda.
- **Excluir:** botão **Remover**; o navegador pede confirmação.

> ⚠️ Excluir um paciente **apaga também todos os exames dele**, sem aviso extra.

### 👨‍⚕️ Área Médica (`/medicos`)

Somente o perfil **Médico**. Cadastre nome, **CRM** (único) e especialidade; edite ou exclua pelos botões da tabela. O Administrador **não** acessa esta área.

### 🧪 Exames (`/exames`)

- **Solicitar:** informe o nome do exame e o **CPF do paciente**. O CPF deve estar **escrito exatamente igual** ao cadastrado (se foi cadastrado como `111.222.333-44`, digite com pontos e traço).
- **Listar:** admin e médico veem todos; o paciente vê só os seus.
- **Excluir:** botão **Excluir** na lista.

### 🙋 Portal do Paciente (`/painel-paciente`)

No login, escolha o perfil **Paciente** e digite o seu **CPF exatamente como foi cadastrado** (ou o ID do paciente). A tela mostra apenas os exames dele. Se nada corresponder, a lista aparece vazia.

### 🔍 Pesquisa (`/busca`)

Caixa **"Pesquisar..."** no topo das páginas. Busca, sem diferenciar maiúsculas de minúsculas, em:

- **pacientes:** nome e CPF;
- **médicos:** nome, CRM e especialidade;
- **exames:** nome do exame.

### 🆘 Triagem & Ajuda (`/ajuda`)

Lista os registros de triagem/ajuda existentes. É **somente leitura**: não há tela para criar registros. O paciente que tenta abrir recebe a página de acesso negado (HTTP 403).

### 💬 Mensagens que podem aparecer

| Mensagem | O que significa |
|---|---|
| "Preencha todos os campos do login." | Faltou o identificador ou o perfil. |
| "Por favor, efetue o login para aceder a esta página." | Você tentou abrir uma página sem estar logado. |
| "Erro: O CPF deve conter 11 números válidos..." | CPF com letras, sinais diferentes de `.` e `-`, ou sem 11 dígitos. |
| "Erro: Insira uma idade válida entre 1 e 120 anos." | Idade fora do limite ou não numérica. |
| "Erro: Já existe um paciente registado com este CPF." | CPF (escrito do mesmo jeito) já cadastrado. |
| "Erro: Já existe um médico registado com este CRM." | CRM já cadastrado. |
| "Paciente não encontrado com o CPF informado para o exame." | Nenhum paciente com esse CPF, escrito exatamente assim. |
| "Área restrita exclusivamente ao corpo médico." | Só o perfil Médico acessa a Área Médica. |
| "Acesso negado..." | O perfil não tem permissão para essa ação. |

---

## 8. Arquitetura e modelo de dados

O `app.py` concentra três camadas: **rotas Flask** (com controle de perfil), **validações** e **modelos SQLAlchemy** que conversam com o SQLite.

```mermaid
flowchart LR
    A[Navegador] -->|HTTP| B[Rotas Flask<br/>+ Flask-Login]
    B --> C[Validações<br/>CPF, idade, campos]
    C -->|SQLAlchemy ORM| D[(SQLite<br/>banco de dados/hospital.db)]
    B -->|Jinja2| E[Templates HTML<br/>+ Bootstrap CDN]
```

```mermaid
erDiagram
    PACIENTES ||--o{ EXAMES : "possui"
    PACIENTES {
        int id PK
        string nome
        string cpf UK
        int idade
        text doenca
    }
    EXAMES {
        int id PK
        string nome_exame
        int paciente_id FK
    }
    MEDICOS {
        int id PK
        string nome
        string crm UK
        string especialidade
    }
    REGISTROS_AJUDA {
        int id PK
        text descricao
        datetime data_criacao
    }
```

| Tabela | Guarda |
|---|---|
| `pacientes` | Nome, CPF (único), idade e diagnóstico (texto livre). |
| `medicos` | Nome, CRM (único) e especialidade. Não se relaciona com pacientes nem exames. |
| `exames` | Nome do exame e o paciente a que pertence (chave estrangeira). **Não** guarda médico, data nem resultado. |
| `registros_ajuda` | Registros de triagem/ocorrências (somente leitura no sistema). |

### Rotas e ações

Todas as rotas devolvem páginas HTML (não há API JSON). Exceto o login, todas exigem estar logado.

| Rota | Métodos | Quem acessa |
|---|---|---|
| `/` | GET, POST | Todos (login) |
| `/logout` | GET | Logado |
| `/visao-geral` | GET | Admin, Médico |
| `/painel-paciente` | GET | Paciente |
| `/pacientes` | GET, POST | Admin, Médico |
| `/pacientes/editar/<id>` | GET, POST | Admin, Médico |
| `/pacientes/apagar/<id>` | **POST** | Admin, Médico |
| `/medicos` | GET, POST | Médico |
| `/medicos/editar/<id>` | GET, POST | Médico |
| `/medicos/apagar/<id>` | **POST** | Médico |
| `/exames` | GET, POST | Todos (POST: Admin, Médico) |
| `/exames/apagar/<id>` | **POST** | Admin, Médico |
| `/ajuda` | GET | Admin, Médico |
| `/busca` | GET | Admin, Médico (`?q=`) |

---

## 9. Limitações conhecidas

Itens confirmados por teste ou leitura do código. Detalhes em [`documentos/RELATORIO_FINAL.md`](documentos/RELATORIO_FINAL.md).

**🔐 Segurança**
- **Não há senha:** qualquer pessoa entra digitando qualquer texto e escolhendo qualquer perfil.
- O perfil enviado no login não é conferido: qualquer valor diferente de "paciente" funciona como perfil interno.
- No portal do paciente, o identificador é comparado ao ID com `LIKE`: digitar `%` mostra os exames do primeiro paciente.
- Sem proteção CSRF, `secret_key` escrita no código e `debug=True`.

**📋 Regras de negócio**
- O CPF só é validado pela quantidade de dígitos e é gravado como digitado: `111.222.333-44` e `11122233344` viram **dois** pacientes.
- Excluir paciente apaga os exames em cascata, sem opção de inativar.
- Sem paginação e sem migrações de banco.

**🎨 Interface**
- Algumas páginas apontam para `static/css/style.css`, que não existe (o arquivo está em `static/style.css`).
- A página de erro 404 aparece sem a mensagem de texto.
- Depende de internet para Bootstrap e ícones.

---

## 10. Testes e documentação adicional

### Testes automatizados

Com o ambiente virtual ativado, na raiz do projeto:

```bash
python -m unittest discover -s tests -v
```

Os testes rodam em uma **cópia temporária** do projeto: **não alteram o seu banco**. Os testes marcados como *expected failure* descrevem problemas conhecidos (seção 9); quando o problema for corrigido, o teste passa a ser reportado como *unexpected success* e basta remover o decorador `@expectedFailure`.

### Documentação

- [Regras de negócio](documentos/REGRAS_DE_NEGOCIO.md)
- [Roteiro de testes e resultados](documentos/ROTEIRO_DE_TESTES.md)
- [Relatório final da análise](documentos/RELATORIO_FINAL.md)
- [Enunciado da SA](documentos/SA_INTEGRAL.md)

---

## 🧩 Resumo rápido

```bash
# 1. Ambiente
python -m venv .venv
source .venv/bin/activate            # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Banco
# Nada a fazer: é criado sozinho na primeira execução.

# 3. Configuração
# Nenhuma obrigatória.

# 4. Execução
python app.py                        # http://127.0.0.1:5000
```