# Roteiro de testes e registro de resultados

## Como ler este documento

- **APROVADO:** o teste foi executado de verdade e o resultado foi o esperado.
- **REPROVADO:** o teste foi executado (ou o defeito foi reproduzido) e o resultado **não** foi o esperado.
- **NÃO TESTADO:** não foi possível executar; o motivo está indicado. **Nenhum item NÃO TESTADO deve ser considerado aprovado.**

### Ambiente em que os testes foram realizados (03/12/2026)

- Sandbox Linux, Python **3.12.3**, **sem acesso à internet**.
- Bibliotecas: copiadas do `.venv` enviado pelo autor (Flask 3.1.3, Flask-Login 0.6.3, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.1.9, Werkzeug 3.1.9). **Portanto não foi uma instalação limpa via `pip`** (ver T02).
- Os testes automáticos usam o *test client* do Flask (simulam requisições HTTP). T05 e T06 usaram o servidor real (`python app.py`) acessado com `curl`.
- **Nenhum teste foi feito em navegador.** Aparência, JavaScript do navegador e carregamento de CDN não foram verificados.
- Os testes automáticos rodam em cópia temporária; o banco do autor não foi tocado.

### Como repetir

```bash
python -m unittest discover -s tests -v
```

Resultado desta execução: **38 testes — 31 passaram, 7 "expected failure"** (defeitos conhecidos, descritos como comportamento esperado). Nenhuma falha inesperada. Se um defeito for corrigido, o teste correspondente aparecerá como "unexpected success": remova o `@unittest.expectedFailure` dele.

---

## Resumo

| Resultado | Quantidade |
|---|---|
| APROVADO | 35 |
| REPROVADO | 9 |
| NÃO TESTADO | 5 |
| **Total** | **49** |

---

## A. Ambiente, instalação e banco

| ID | O que verifica | Resultado | Evidência / observação |
|---|---|---|---|
| T01 | O `requirements.txt` **original** (Flask, Flask-Login, Werkzeug) basta para o sistema iniciar | **REPROVADO** | Num ambiente só com essas bibliotecas, `import app` falha: `ModuleNotFoundError: No module named 'flask_sqlalchemy'`. Corrigido depois, ver T03. |
| T02 | `pip install -r requirements.txt` em ambiente virtual limpo | **NÃO TESTADO** | O sandbox não tem internet (`pip` não encontrou nenhum pacote). Precisa ser repetido em um computador com internet. |
| T03 | `requirements.txt` lista todas as bibliotecas importadas pelo `app.py` | APROVADO | Teste automático, após acrescentar `Flask-SQLAlchemy>=3.1,<4.0`. |
| T04 | Banco é inicializado: `create_all` cria as 4 tabelas em um banco vazio | APROVADO | Teste automático. |
| T05 | `python app.py` inicia sem erros e a página de login responde | APROVADO | Servidor real: log com `Running on http://127.0.0.1:5000`; `GET /` → HTTP 200. (Com bibliotecas do `.venv` do autor, não instalação limpa.) |
| T06 | Os dados continuam após reiniciar o servidor | APROVADO | Paciente cadastrado via `curl`; servidor reiniciado; o paciente continuou na listagem. |
| T44 | `banco_de_dados/estrutura.sql` executa e cria as 4 tabelas | APROVADO | Executado com o módulo `sqlite3` do Python. |
| T45 | `banco_de_dados/crud.sql` executa do começo ao fim | APROVADO | Executado após `estrutura.sql`; o DELETE final deixou 0 pacientes, como esperado. |
| T50 | Seguir o README em um computador novo (Windows, PowerShell) | **NÃO TESTADO** | Sem acesso a um computador novo nem à internet. Os comandos do README seguem o padrão do Python/Flask, mas não foram executados em ambiente limpo. |

## B. Login e sessão

| ID | O que verifica | Resultado | Evidência |
|---|---|---|---|
| T07 | Abrir página interna sem login redireciona ao login | APROVADO | Automático (`/?next=...`). |
| T08 | Login redireciona conforme o perfil | APROVADO | Admin e médico → `/visao-geral`; paciente → `/painel-paciente`. |
| T09 | Login com campo vazio é recusado com mensagem | APROVADO | "Preencha todos os campos do login." |
| T10 | Login **exige senha** | **REPROVADO** | Não existe senha; qualquer texto + perfil entra. (expected failure) |
| T11 | Perfil inventado (`superusuario`) é recusado | **REPROVADO** | Foi aceito e liberou telas internas. (expected failure) |
| T12 | Logout encerra a sessão | APROVADO | Após sair, a página interna volta a redirecionar ao login. |

## C. Pacientes (cadastro, validação, alteração, exclusão)

| ID | O que verifica | Resultado | Evidência |
|---|---|---|---|
| T13 | Cadastro válido grava o paciente | APROVADO | Mensagem de sucesso e +1 registro. |
| T14 | CPF inválido (`abc`, curto, com letra, negativo) é recusado | APROVADO | "O CPF deve conter 11 números..." e nada gravado. |
| T15 | Idade inválida (0, 121, −5, texto) é recusada | APROVADO | Mensagens corretas; nada gravado. |
| T16 | Campos obrigatórios vazios são recusados | APROVADO | "...preencha todos os campos obrigatórios". |
| T17 | CPF repetido (idêntico) é recusado | APROVADO | "Já existe um paciente registado com este CPF." |
| T18 | O **mesmo CPF com e sem pontuação** é tratado como duplicado | **REPROVADO** | `555.666.777-88` e `55566677788` geraram 2 pacientes. (expected failure) |
| T19 | Editar preserva o identificador | APROVADO | ID igual, dados novos. |
| T20 | Editar para o CPF de outro paciente é recusado | APROVADO | "Já existe outro paciente registado com este CPF." |
| T21 | Excluir paciente (POST) funciona | APROVADO | |
| T22 | Abrir a URL de exclusão no navegador (GET) **não** exclui | APROVADO | HTTP 405; registro permanece. |
| T23 | Excluir paciente com exame não deixa exames órfãos | APROVADO | Os exames do paciente são apagados junto (cascade do ORM). |
| T24 | Exclusão de paciente com exames tem aviso específico ou política de inativação (item 6 da devolutiva) | **REPROVADO** | Verificado pelo código e por T23: só há o `confirm()` genérico; exames somem sem aviso; não há inativação. |
| T25 | Admin não altera diagnóstico; médico altera | APROVADO | |
| T26 | Admin cadastra com diagnóstico padrão "Aguardando avaliação médica" | APROVADO | |

## D. Médicos

| ID | O que verifica | Resultado | Evidência |
|---|---|---|---|
| T27 | Cadastro válido; CRM repetido recusado | APROVADO | Mensagens "Médico cadastrado com sucesso!" e "Já existe um médico registado com este CRM." |
| T28 | Edição com campos vazios não grava nada | APROVADO | Dados originais preservados. |
| T29 | Editar e excluir médico (GET na exclusão responde 405) | APROVADO | |
| T30 | Área Médica só abre para o perfil médico | APROVADO | Admin e paciente são redirecionados. |
| T42 | A tela **Editar Médico exibe** a mensagem de erro de validação | **REPROVADO** | `editar_medico.html` não exibe mensagens. (expected failure) |

## E. Exames

| ID | O que verifica | Resultado | Evidência |
|---|---|---|---|
| T31 | Solicitar exame com CPF existente (igual ao cadastrado) | APROVADO | |
| T32 | CPF inexistente é recusado | APROVADO | "Paciente não encontrado com o CPF informado...". |
| T33 | Paciente não solicita nem exclui exame | APROVADO | |
| T34 | Paciente vê só os próprios exames | APROVADO | Exame de outro paciente não aparece. |
| T35 | Excluir exame (GET → 405, POST exclui) | APROVADO | |
| T43 | Identificador com curinga (`%`) **não** mostra exames de outro paciente | **REPROVADO** | `%` retornou os exames do primeiro paciente. (expected failure) |

## F. Navegação, busca, triagem e páginas de erro

| ID | O que verifica | Resultado | Evidência |
|---|---|---|---|
| T36 | Todas as páginas principais abrem sem erro de servidor, por perfil | APROVADO | 200/403/404 conforme esperado. |
| T37 | Busca encontra paciente pelo nome (sem diferenciar maiúsculas) | APROVADO | |
| T38 | Paciente não acessa telas internas | APROVADO | |
| T39 | Triagem & Ajuda abre para admin e médico | APROVADO | |
| T40 | Página 404 mostra a mensagem "Página não encontrada" | **REPROVADO** | Corpo com `<p></p>` vazio: `app.py` envia `erro`, o template lê `mensagem`. (expected failure) |
| T41 | O CSS referenciado pelos templates (`static/css/style.css`) existe | **REPROVADO** | HTTP 404; o arquivo está em `static/style.css`. (expected failure) |

## G. Interface e usabilidade

| ID | O que verifica | Resultado | Evidência |
|---|---|---|---|
| T46 | As mensagens exibidas ao usuário são compreensíveis | **NÃO TESTADO** | Requer pessoa real. Revisão de texto: mensagens de validação estão claras e em português; em erros inesperados aparece o texto técnico da exceção (`Erro ao salvar: ...`). |
| T47 | Aparência e layout das páginas no navegador (inclusive ao reduzir a janela) | **NÃO TESTADO** | Sem navegador e sem internet para os CDN. |
| T48 | A janela `confirm()` ao remover funciona no navegador | **NÃO TESTADO** | Sem navegador. Só foi testado o lado do servidor (apenas POST exclui). |

---

## Roteiro manual para repetir em um computador novo (usuário que nunca viu o sistema)

Use uma pasta limpa, sem `.venv` nem `banco de dados/hospital.db`. Marque cada passo como APROVADO, REPROVADO ou NÃO TESTADO.

1. Seguir o README, seção 4, até `pip install -r requirements.txt` sem erro. *(T02 / T50)*
2. `python app.py` → aparece `Running on http://127.0.0.1:5000` e a pasta `banco de dados/` é criada. *(T05)*
3. Abrir http://127.0.0.1:5000 → tela "MedCore Acesso" com o visual completo. *(T47)*
4. Entrar como **Médico**; confirmar Visão Geral com totais 0.
5. Cadastrar médico → aparece na lista com mensagem de sucesso.
6. Tentar cadastrar o mesmo CRM → mensagem de erro. *(T27)*
7. Cadastrar paciente com CPF `111.222.333-44` → sucesso.
8. Tentar CPF `abc`, idade `0` e idade `200` → mensagens de erro e nada gravado. *(T14, T15)*
9. Solicitar exame com o CPF igual ao cadastrado → sucesso; com CPF inexistente → erro. *(T31, T32)*
10. Editar o paciente (nome e idade) → dados atualizados, mesmo ID. *(T19)*
11. Pesquisar pelo nome do paciente → aparece nos resultados. *(T37)*
12. Remover o exame; remover o paciente; confirmar que a janela de confirmação aparece. *(T48, T21)*
13. Sair e entrar como **Paciente** com o CPF → ver só os próprios exames; tentar abrir `/pacientes` → é redirecionado. *(T34, T38)*
14. Entrar como **Administrador** → abrir Área Médica → recebe aviso de acesso restrito. *(T30)*
15. Parar (`Ctrl+C`) e iniciar de novo → os dados continuam. *(T06)*
16. Rodar `python -m unittest discover -s tests -v` → "OK (expected failures=7)".
