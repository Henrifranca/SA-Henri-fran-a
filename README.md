# Relatório final — análise e preparação do projeto para entrega

Projeto: **MedCore — Sistema Hospitalar** (pasta `SA-Henri-fran-a`) · Data da análise: 03/12/2026

> **Regra seguida:** o código e o visual foram preservados. As alterações em arquivos existentes foram apenas **comentários/docstrings** e **uma linha acrescentada** ao `requirements.txt`. Os problemas encontrados estão descritos na seção 4 com a correção proposta; **nenhum foi corrigido sem a sua aprovação**, porque quase todos mudam regras de negócio ou o visual.

---

## 1. O que foi analisado

- Toda a estrutura de pastas (ignorando `.git`, `.venv` e `__pycache__`), `.gitignore`, `requirements.txt` e histórico de commits.
- `app.py` completo (608 linhas originais): configuração, 4 modelos, login, 14 rotas e o tratador de erro 404.
- Os 13 templates HTML, `static/style.css` (≈ 420 linhas) e a ausência de JavaScript próprio (`interface/script.js` vazio).
- Banco: `banco_de_dados/estrutura.sql` e `crud.sql` (executados), e o banco `instance/hospital.db` (estrutura conferida).
- Versão anterior: `models/`, `services/sistema_hospitalar.py`, `sistema_hospitalar.json`, `interface/` — confirmado que **o `app.py` não os importa**.
- Documentos do curso: `README.md` original (modelo do professor), `documentos/SA_INTEGRAL.md`, `Comentários.md` (devolutiva B4).
- O sistema foi **executado** (test client e servidor real) para confirmar o comportamento.

Fluxo de uso identificado: login (sem senha) → escolha de perfil → Visão Geral (admin/médico) ou Portal do Paciente → cadastros de pacientes, médicos e exames → consulta/pesquisa → edição/exclusão → Triagem & Ajuda (leitura) → logout.

## 2. O que foi documentado

- **Código Python (`app.py`):** docstring do módulo (visão geral, perfis, onde ficam os dados), docstring de cada rota com suas regras, dos 4 modelos e das classes de login; notas sobre `secret_key`, as duas pastas de banco e o defeito do erro 404.
- **Versão anterior (`models/`, `services/`):** cabeçalhos identificando-a como não usada e resumindo suas regras.
- **HTML:** comentário de cabeçalho (invisível ao navegador, sintaxe Jinja `{# #}`) em cada um dos 13 templates, informando rota, perfis e particularidades. `interface/static/index.html` recebeu um aviso HTML de que é protótipo.
- **CSS:** comentário de cabeçalho em `static/style.css` e em `interface/static/style.css`. As 7 seções que já tinham título foram mantidas.
- **JavaScript:** não há código próprio a documentar; registrado no README.
- **Novos arquivos:** `README.md` (reescrito), `documentos/REGRAS_DE_NEGOCIO.md`, `documentos/ROTEIRO_DE_TESTES.md`, `documentos/RELATORIO_FINAL.md`, `tests/test_sistema.py`.
- O README original (instruções do professor sobre o repositório-modelo) foi **preservado** em `documentos/README_ORIGINAL_DA_SA.md`, porque descrevia uma estrutura que não existe mais e não servia como README do projeto.

## 3. Arquivos modificados

| Arquivo | Tipo de alteração | Comportamento alterado? |
|---|---|---|
| `app.py` | +116 linhas de docstrings/comentários; **0 linhas originais removidas ou alteradas**; árvore sintática (AST) idêntica à original, ignorando docstrings | Não |
| `templates/*.html` (13) | 1 linha de comentário Jinja no início de cada | Não (comentário não é enviado ao navegador; todas as páginas foram renderizadas nos testes) |
| `static/style.css` | Bloco de comentário no início | Não |
| `interface/static/index.html`, `interface/static/style.css` | Comentário de aviso no início | Não |
| `models/*.py` (4), `services/sistema_hospitalar.py` | Docstrings de módulo/classe | Não (a versão antiga continua funcionando; testada a fila de prioridade) |
| `requirements.txt` | **+1 linha:** `Flask-SQLAlchemy>=3.1,<4.0` | Sim, corrige a instalação (ver P1) |
| `README.md` | Reescrito (original preservado em `documentos/`) | — |
| `Comentários.md` | Nenhuma alteração de conteúdo (nome com acento restaurado ao compactar) | Não |

Arquivos criados: `documentos/REGRAS_DE_NEGOCIO.md`, `documentos/ROTEIRO_DE_TESTES.md`, `documentos/RELATORIO_FINAL.md`, `documentos/README_ORIGINAL_DA_SA.md`, `tests/test_sistema.py`.
Nenhum arquivo foi renomeado, movido ou excluído. Os terminadores de linha (CRLF) originais foram mantidos.

## 4. Problemas encontrados

Para cada item: **o que está errado → correção proposta (que preserva o funcionamento) → impacto**. Prioridade: 🔴 alta · 🟡 média · 🟢 baixa.

| # | Prio. | Problema (confirmado) | Correção proposta | Impacto esperado |
|---|---|---|---|---|
| P1 | 🔴 | `requirements.txt` não listava Flask-SQLAlchemy: em computador novo, `python app.py` falha com `ModuleNotFoundError` (T01). | **JÁ APLICADO:** acrescentada a linha `Flask-SQLAlchemy>=3.1,<4.0`. | Nenhum no código; corrige a instalação. |
| P2 | 🔴 | **Login sem senha** e `perfil` não validado; qualquer pessoa assume qualquer perfil ou o CPF de qualquer paciente (T10, T11). | Criar tabela de usuários com senha em hash (`werkzeug.security`), validar `perfil` contra a lista. | Muda a regra de acesso e exige cadastro de usuários — **decisão sua/do professor**. |
| P3 | 🔴 | Portal do paciente usa `.like(identificador)`: digitar `%` mostra exames do primeiro paciente (T43). | Trocar `.like` por igualdade (`==`) e decidir se o ID também deve ser aceito. | Pequeno; muda quem consegue ver o quê. |
| P4 | 🟡 | CSS: `login`, `index`, `pacientes`, `editar_paciente` e `ajuda` apontam para `static/css/style.css`, que não existe (T41); `medicos`, `exames`, `busca`, `editar_medico` e `painel_paciente` nem tentam carregar o CSS próprio. | Opção A: corrigir o caminho para `style.css`. Opção B: criar `static/css/` e mover o arquivo. | **Pode mudar a aparência atual** (os estilos próprios passariam a valer nessas páginas). Só aplicar depois de ver no navegador como fica. Por isso **não alterei**. |
| P5 | 🟡 | CPF gravado como digitado: `111.222.333-44` e `11122233344` viram dois pacientes; exame exige CPF idêntico (T18). Sem validação dos dígitos verificadores. | Padronizar (guardar só dígitos) em cadastro, edição e exames; opcionalmente validar dígitos. | Muda a regra; dados já gravados com pontuação precisariam ser convertidos. |
| P6 | 🟡 | Excluir paciente apaga os exames em cascata sem aviso; sem inativação (T23, T24; item 6 da devolutiva). | Definir política: bloquear exclusão se houver exames, **ou** adicionar campo "ativo" (inativar), **ou** ao menos avisar quantos exames serão apagados no `confirm()`. | Muda regra de negócio — decisão sua. |
| P7 | 🟡 | Sem proteção CSRF; `secret_key` fixa no código; `debug=True`. | `Flask-WTF`/`CSRFProtect`; chave por variável de ambiente; `debug` só em desenvolvimento. | Requer nova dependência e `token` nos formulários. |
| P8 | 🟢 | Erro 404 sem mensagem: o `app.py` envia `erro=` e `erro.html` lê `mensagem` (T40). As classes `painel`/`botao-link` não existem no CSS. | Trocar `erro=` por `mensagem=` (uma palavra) no `app.py`. | Mínimo e seguro. |
| P9 | 🟢 | `editar_medico.html`, `busca.html` e `painel_paciente.html` não exibem mensagens (T42). Ex.: o paciente barrado em `/pacientes` é levado ao painel sem ver o motivo; o aviso aparece depois, em outra página. | Inserir nelas o mesmo bloco `get_flashed_messages` das demais telas. | Só acrescenta HTML; não remove nada. |
| P10 | 🟢 | Triagem & Ajuda é somente leitura: a tabela existe, mas nenhuma tela cria registros. | Decidir: implementar o formulário (a versão antiga em JSON tinha `registrar_ajuda`) ou registrar como fora de escopo. | Nova funcionalidade — decisão sua. |
| P11 | 🟢 | Duas fontes de dados/implementações (JSON antigo × SQLite atual) — item 4 da devolutiva. Identificadas como "versão anterior" nos comentários, mas continuam na raiz. | Mover `models/`, `services/`, `interface/` e o `.json` para uma pasta `legado/` ou removê-los se o professor permitir. | Renomear/mover é decisão sua (pedi para não mexer em nomes). |
| P12 | 🟢 | `estrutura.sql` usa `AUTOINCREMENT` e `ON DELETE CASCADE`; o banco criado pelo app não tem nenhum dos dois. `crud.sql` está preenchido e executa (T45). | Alinhar o SQL ao esquema real, ou explicar a diferença na apresentação (já anotada no README). | Só documentação. |
| P13 | 🟢 | Pastas `banco de dados/` (em uso, com espaços) e `banco_de_dados/` (scripts) com nomes quase iguais; `instance/hospital.db` é um banco antigo que o app não usa e contém 1 paciente e 1 médico com valores que parecem de teste. | Confirmar que os dados são fictícios e excluir `instance/hospital.db` antes de entregar. (O `.gitignore` já impede o `*.db` de ir ao Git.) | Nenhum no sistema. |
| P14 | 🟢 | Erros inesperados mostram o texto técnico da exceção ao usuário (`Erro ao salvar: ...`). | Mostrar mensagem genérica e registrar o detalhe em log. | Pequeno. |
| P15 | 🟢 | Depende de CDN (Bootstrap, Font Awesome): sem internet o visual não carrega (verificado pela leitura dos templates; não testado em navegador). | Citar no README (feito) ou baixar os arquivos para `static/`. | — |

### Situação dos pontos da devolutiva (`Comentários.md`, 02/12/2026)

| Item da devolutiva | Situação verificada agora |
|---|---|
| 3. `crud.sql` vazio | **Resolvido:** preenchido e executável (T45). |
| 4. Duas fontes de informação | **Parcial:** legado identificado em comentários, mas ainda na raiz (P11). |
| 5. Rotas de exclusão sem POST | **Parcialmente resolvido:** só aceitam POST e têm `confirm()` (T22); falta CSRF (P7). |
| 6. Preservar relacionamentos | **Não resolvido:** cascata silenciosa (P6). |
| Teste "reiniciar a aplicação e manter registros" | **APROVADO** (T06). |

## 5. Testes executados

49 casos no total (ver `documentos/ROTEIRO_DE_TESTES.md`): 38 automáticos (`tests/test_sistema.py`), testes com servidor real e `curl`, execução dos scripts SQL e verificação do `requirements.txt` original.

## 6. Testes aprovados e reprovados

| Resultado | Qtde | Quais |
|---|---|---|
| APROVADO | 35 | Cadastros, validações, edições, exclusões (só POST), permissões, busca, páginas, banco, persistência, scripts SQL, servidor |
| REPROVADO | 9 | T01 (requirements original), T10 (sem senha), T11 (perfil livre), T18 (CPF com/sem pontuação), T24 (política de exclusão), T40 (404 sem texto), T41 (CSS inexistente), T42 (aviso não exibido), T43 (curinga `%`) |
| NÃO TESTADO | 5 | T02 (`pip` limpo, sem internet), T46 (compreensão real das mensagens), T47 (aparência no navegador), T48 (`confirm()` no navegador), T50 (README em computador novo) |

## 7. Limitações que permanecem

Todas as do README, seção 8 (itens P2 a P15 acima, mais os limites de escopo: sem paginação, sem migrações, exame sem médico/data/resultado). Além disso, **o que não foi verificado**: o visual real das páginas, o JavaScript no navegador, a instalação em ambiente limpo e a versão mínima do Python.

## 8. Como outra pessoa pode instalar e executar

```bash
git clone https://github.com/Henrifranca/SA-Henri-fran-a.git   # ou extrair o .zip
cd SA-Henri-fran-a
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py                        # abrir http://127.0.0.1:5000
```

Detalhes e manual de uso: `README.md`.

### Checklist antes de entregar

- [ ] Enviar **sem** `.venv/` (≈ 39 MB, criada para o seu computador) e sem `__pycache__/`.
- [ ] Decidir o que fazer com `instance/hospital.db` (P13) e se `Comentários.md` (devolutiva do professor) deve acompanhar a entrega.
- [ ] Decidir quais problemas da seção 4 serão corrigidos antes da entrega (sugestão de ordem: P8, P9, P3, P4, P6, P2).
- [ ] Repetir T02, T47, T48 e T50 em um computador com internet e navegador.
- [ ] Fazer o `commit` das mudanças (`git add . && git commit`).
