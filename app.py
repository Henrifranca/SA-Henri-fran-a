"""
MedCore — Sistema Hospitalar (aplicação web em Flask).

Este é o ARQUIVO PRINCIPAL: contém a configuração, os modelos do banco, o login e
todas as rotas (páginas) do sistema. Para iniciar:  python app.py
e abrir http://127.0.0.1:5000 no navegador.

Visão geral
-----------
* Banco de dados: SQLite, gerenciado pelo SQLAlchemy (ORM). O arquivo é criado
  automaticamente em "banco de dados/hospital.db" na primeira execução.
* Telas: templates Jinja2 na pasta "templates/"; estilos em "static/".
* Perfis de acesso (escolhidos no login): "admin", "medico" e "paciente".
  ATENÇÃO: o login NÃO tem senha e não consulta o banco — o perfil escolhido é
  confiado como está (ver README, seção Limitações).
* Entidades: Paciente, Médico, Exame (pertence a um paciente) e Registro de Ajuda.

As pastas "models/" e "services/" e o arquivo "sistema_hospitalar.json" são uma
versão ANTERIOR (armazenamento em JSON) e NÃO são usados por este arquivo.
"""

from datetime import datetime
from functools import wraps
import os

from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError

# Cria a aplicação Flask e configura a chave usada nas sessões.
# NOTA: a chave está escrita no código (serve só para estudo/demonstração). Em uso
# real ela deve vir de uma variável de ambiente e nunca ser publicada.
app = Flask(__name__)
app.secret_key = "chave_secreta_hospital_segura"

# Configuração do Banco de Dados SQLite para salvar dentro da pasta 'banco de dados'
# (com espaços). Não confundir com 'banco_de_dados/' (com sublinhado), que guarda
# apenas os scripts SQL de documentação: estrutura.sql e crud.sql.
basedir = os.path.abspath(os.path.dirname(__file__))
db_dir = os.path.join(basedir, 'banco de dados')
if not os.path.exists(db_dir):
    os.makedirs(db_dir)

app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(db_dir, 'hospital.db')}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


# ==========================================
# FUNÇÕES AUXILIARES DE VALIDAÇÃO
# ==========================================

def validar_cpf(cpf_texto):
    """
    Valida se o CPF contém exatamente 11 dígitos numéricos positivos.
    Remove pontos e traços de formatação antes de validar.

    Limites conhecidos: não confere os dígitos verificadores e não padroniza o valor
    — quem chama grava o texto exatamente como foi digitado (com ou sem pontuação).
    """
    cpf_limpo = cpf_texto.replace(".", "").replace("-", "").strip()
    if not cpf_limpo.isdigit() or len(cpf_limpo) != 11:
        return False
    return True


# ==========================================
# MODELOS DO BANCO DE DADOS (SQL)
# ==========================================

class PacienteModel(db.Model):
    """
    Tabela "pacientes". CPF é único. "doenca" guarda o diagnóstico (texto livre).
    Relação 1-N com exames: com cascade="all, delete-orphan", EXCLUIR um paciente
    também exclui todos os exames dele (feito pelo ORM, sem aviso ao usuário).
    """
    __tablename__ = "pacientes"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    cpf = db.Column(db.String(20), unique=True, nullable=False)
    idade = db.Column(db.Integer, nullable=False)
    doenca = db.Column(db.Text, nullable=True)

    exames = db.relationship(
        "ExameModel",
        backref="paciente_rel",
        lazy=True,
        cascade="all, delete-orphan",
    )


class MedicoModel(db.Model):
    """Tabela "medicos". O CRM é único. Não há relação com pacientes nem com exames."""
    __tablename__ = "medicos"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    crm = db.Column(db.String(20), unique=True, nullable=False)
    especialidade = db.Column(db.String(50), nullable=False)


class ExameModel(db.Model):
    """
    Tabela "exames": nome do exame + paciente a que pertence (chave estrangeira).
    Não guarda médico solicitante, data nem resultado.
    """
    __tablename__ = "exames"

    id = db.Column(db.Integer, primary_key=True)
    nome_exame = db.Column(db.String(100), nullable=False)
    paciente_id = db.Column(
        db.Integer, db.ForeignKey("pacientes.id"), nullable=False
    )


class AjudaModel(db.Model):
    """
    Tabela "registros_ajuda" (triagem/ocorrências). Hoje a aplicação só LÊ esses
    registros (tela Triagem & Ajuda); não existe tela nem rota para criá-los.
    """
    __tablename__ = "registros_ajuda"

    id = db.Column(db.Integer, primary_key=True)
    descricao = db.Column(db.Text, nullable=False)
    data_criacao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


# ==========================================
# CONFIGURAÇÃO DO FLASK-LOGIN
# ==========================================

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = (
    "Por favor, efetue o login para aceder a esta página."
)
login_manager.login_message_category = "danger"


class UsuarioLogado(UserMixin):
    """
    Usuário "em memória" exigido pelo Flask-Login. Não é uma tabela do banco: guarda
    apenas o identificador digitado no login e o perfil escolhido.
    """

    def __init__(self, id, perfil):
        self.id = id
        self.perfil = perfil


@login_manager.user_loader
def load_user(user_id):
    """Reconstrói o usuário a cada requisição a partir dos dados guardados na sessão."""
    if "usuario" in session and session.get("usuario") == user_id:
        return UsuarioLogado(user_id, session.get("perfil"))
    return None


# ==========================================
# LOGIN E LOGOUT
# ==========================================

@app.route("/", methods=["GET", "POST"])
def login():
    """
    Tela de login (GET) e entrada no sistema (POST).

    Regra atual: não há senha. Basta informar um identificador (texto livre: nome,
    CPF ou CRM) e escolher o perfil; os dois campos são obrigatórios. O valor de
    "perfil" não é conferido contra a lista admin/medico/paciente. Paciente vai para
    /painel-paciente; os demais perfis vão para /visao-geral.
    """
    if current_user.is_authenticated:
        if current_user.perfil == "paciente":
            return redirect(url_for("painel_paciente"))
        return redirect(url_for("index"))

    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        perfil = request.form.get("perfil")

        if not usuario or not perfil:
            flash("Preencha todos os campos do login.", "danger")
            return redirect(url_for("login"))

        user_obj = UsuarioLogado(usuario, perfil)
        login_user(user_obj)

        session["usuario"] = usuario
        session["perfil"] = perfil

        flash(f"Acesso liberado! Perfil ativo: {perfil.capitalize()}.", "success")

        if perfil == "paciente":
            return redirect(url_for("painel_paciente"))

        return redirect(url_for("index"))

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    """Encerra a sessão (Flask-Login e sessão do Flask) e volta ao login."""
    logout_user()
    session.clear()
    flash("Sessão encerrada com segurança.", "success")
    return redirect(url_for("login"))


# ==========================================
# VISÃO GERAL (ADMIN/MÉDICO)
# ==========================================

@app.route("/visao-geral")
@login_required
def index():
    """
    Página inicial de admin/médico: totais de pacientes, médicos, exames e registros
    de ajuda. Paciente é redirecionado ao próprio painel.
    """
    if current_user.perfil == "paciente":
        return redirect(url_for("painel_paciente"))

    try:
        total_pacientes = PacienteModel.query.count()
        total_medicos = MedicoModel.query.count()
        total_exames = ExameModel.query.count()
        total_ajuda = AjudaModel.query.count()
    except Exception:
        total_pacientes = total_medicos = total_exames = total_ajuda = 0

    return render_template(
        "index.html",
        total_pacientes=total_pacientes,
        total_medicos=total_medicos,
        total_exames=total_exames,
        total_ajuda=total_ajuda,
    )


# ==========================================
# PAINEL ESPECÍFICO DO PACIENTE
# ==========================================

@app.route("/painel-paciente")
@login_required
def painel_paciente():
    """
    Portal do paciente: mostra somente os exames do paciente logado.

    O vínculo é feito comparando o identificador digitado no login com o CPF
    cadastrado (ou com o ID numérico do paciente, pelo filtro .like). Se nada
    corresponder, a lista aparece vazia. Perfis que não são "paciente" são barrados.
    """
    perfil = current_user.perfil
    usuario_logado = current_user.id

    if perfil != "paciente":
        flash("Acesso restrito a pacientes.", "danger")
        return redirect(url_for("index"))

    exames_paciente = []
    try:
        paciente_obj = PacienteModel.query.filter(
            (PacienteModel.cpf == usuario_logado)
            | (PacienteModel.id.like(usuario_logado))
        ).first()
        if paciente_obj:
            exames_paciente = [
                {"id": e.id, "nome_exame": e.nome_exame, "paciente": paciente_obj.cpf}
                for e in paciente_obj.exames
            ]
    except Exception:
        exames_paciente = []

    return render_template(
        "painel_paciente.html",
        exames=exames_paciente,
        usuario=usuario_logado,
    )


# ==========================================
# GESTÃO DE PACIENTES (CRUD Completo com Validação)
# ==========================================

@app.route("/pacientes", methods=["GET", "POST"])
@login_required
def pacientes():
    """
    Lista (GET) e cadastra (POST) pacientes. Acesso: admin e médico.

    Regras do cadastro: nome, CPF e idade são obrigatórios; CPF com 11 dígitos
    (validar_cpf); idade inteira entre 1 e 120; CPF não pode se repetir (o banco
    recusa e o erro é tratado). O diagnóstico ("doenca") só é aceito do perfil médico;
    quando o admin cadastra, grava-se "Aguardando avaliação médica".
    """
    perfil = current_user.perfil

    if perfil == "paciente":
        flash("Acesso negado. Você só pode visualizar seus próprios exames.", "danger")
        return redirect(url_for("painel_paciente"))

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        cpf = request.form.get("cpf", "").strip()
        idade_str = request.form.get("idade", "").strip()
        doenca = (
            request.form.get("doenca")
            if perfil == "medico"
            else "Aguardando avaliação médica"
        )

        if not nome or not cpf or not idade_str:
            flash("Por favor, preencha todos os campos obrigatórios.", "danger")
            return redirect(url_for("pacientes"))

        if not validar_cpf(cpf):
            flash("Erro: O CPF deve conter 11 números válidos (não são aceitos valores negativos ou letras).", "danger")
            return redirect(url_for("pacientes"))

        try:
            idade = int(idade_str)
            if idade <= 0 or idade > 120:
                flash("Erro: Insira uma idade válida entre 1 e 120 anos.", "danger")
                return redirect(url_for("pacientes"))
        except ValueError:
            flash("Erro: A idade deve ser um número inteiro.", "danger")
            return redirect(url_for("pacientes"))

        try:
            novo_paciente = PacienteModel(
                nome=nome, cpf=cpf, idade=idade, doenca=doenca
            )
            db.session.add(novo_paciente)
            db.session.commit()
            flash("Paciente registrado com sucesso!", "success")
        except IntegrityError:
            db.session.rollback()
            flash("Erro: Já existe um paciente registado com este CPF.", "danger")
        except Exception as e:
            db.session.rollback()
            flash(f"Erro ao salvar: {str(e)}", "danger")

        return redirect(url_for("pacientes"))

    pacientes_lista = PacienteModel.query.all()
    return render_template(
        "pacientes.html", pacientes=pacientes_lista, perfil=perfil
    )


@app.route("/pacientes/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar_paciente(id):
    """
    Edita nome, CPF e idade de um paciente (admin e médico), com as mesmas validações
    do cadastro. Só o médico altera o diagnóstico. O ID nunca muda.
    """
    if current_user.perfil == "paciente":
        flash("Acesso negado.", "danger")
        return redirect(url_for("painel_paciente"))

    paciente = PacienteModel.query.get_or_404(id)

    if request.method == "POST":
        nome_novo = request.form.get("nome", "").strip()
        cpf_novo = request.form.get("cpf", "").strip()
        idade_str = request.form.get("idade", "").strip()

        if not nome_novo or not cpf_novo or not idade_str:
            flash("Preencha todos os campos obrigatórios.", "danger")
            return redirect(url_for("editar_paciente", id=id))

        if not validar_cpf(cpf_novo):
            flash("Erro: O CPF deve conter 11 números válidos (não são aceitos valores negativos ou letras).", "danger")
            return redirect(url_for("editar_paciente", id=id))

        try:
            idade = int(idade_str)
            if idade <= 0 or idade > 120:
                flash("Erro: Insira uma idade válida entre 1 e 120 anos.", "danger")
                return redirect(url_for("editar_paciente", id=id))

            paciente.nome = nome_novo
            paciente.cpf = cpf_novo
            paciente.idade = idade

            if current_user.perfil == "medico":
                paciente.doenca = request.form.get("doenca", "").strip()

            db.session.commit()
            flash("Paciente atualizado com sucesso!", "success")
            return redirect(url_for("pacientes"))
        except ValueError:
            flash("Erro: A idade deve ser um número inteiro.", "danger")
        except IntegrityError:
            db.session.rollback()
            flash("Erro: Já existe outro paciente registado com este CPF.", "danger")
        except Exception as e:
            db.session.rollback()
            flash(f"Erro ao atualizar: {str(e)}", "danger")

    return render_template("editar_paciente.html", paciente=paciente, perfil=current_user.perfil)


@app.route("/pacientes/apagar/<int:id>", methods=["POST"])
@login_required
def apagar_paciente(id):
    """
    Exclui um paciente (admin e médico). Aceita só POST — abrir a URL no navegador não
    exclui. Os exames do paciente são excluídos junto (ver PacienteModel).
    """
    if current_user.perfil == "paciente":
        return redirect(url_for("painel_paciente"))

    paciente = PacienteModel.query.get_or_404(id)
    try:
        db.session.delete(paciente)
        db.session.commit()
        flash("Paciente removido com sucesso!", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erro ao remover paciente: {str(e)}", "danger")

    return redirect(url_for("pacientes"))


# ==========================================
# ÁREA MÉDICA
# ==========================================

@app.route("/medicos", methods=["GET", "POST"])
@login_required
def medicos():
    """
    Lista (GET) e cadastra (POST) médicos. Acesso exclusivo do perfil "medico"
    (o admin NÃO entra). Nome, CRM e especialidade são obrigatórios; CRM é único.
    """
    if current_user.perfil != "medico":
        flash("Área restrita exclusivamente ao corpo médico.", "danger")
        return redirect(url_for("index"))

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        crm = request.form.get("crm", "").strip()
        especialidade = request.form.get("especialidade", "").strip()

        if not nome or not crm or not especialidade:
            flash("Por favor, preencha todos os campos do médico.", "danger")
            return redirect(url_for("medicos"))

        try:
            novo_medico = MedicoModel(
                nome=nome, crm=crm, especialidade=especialidade
            )
            db.session.add(novo_medico)
            db.session.commit()
            flash("Médico cadastrado com sucesso!", "success")
        except IntegrityError:
            db.session.rollback()
            flash("Erro: Já existe um médico registado com este CRM.", "danger")
        except Exception as e:
            db.session.rollback()
            flash(f"Erro ao salvar: {str(e)}", "danger")

        return redirect(url_for("medicos"))

    medicos_lista = MedicoModel.query.all()
    return render_template("medicos.html", medicos=medicos_lista)


@app.route("/medicos/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar_medico(id):
    """
    Edita um médico (somente perfil "medico"). Os atributos são alterados no objeto
    antes da validação, mas só vão ao banco no commit: se algum campo vier vazio,
    nada é gravado.
    """
    if current_user.perfil != "medico":
        flash("Acesso negado.", "danger")
        return redirect(url_for("index"))

    medico = MedicoModel.query.get_or_404(id)

    if request.method == "POST":
        medico.nome = request.form.get("nome", "").strip()
        medico.crm = request.form.get("crm", "").strip()
        medico.especialidade = request.form.get("especialidade", "").strip()

        if not medico.nome or not medico.crm or not medico.especialidade:
            flash("Preencha todos os campos do médico.", "danger")
            return redirect(url_for("editar_medico", id=id))

        try:
            db.session.commit()
            flash("Médico atualizado com sucesso!", "success")
            return redirect(url_for("medicos"))
        except IntegrityError:
            db.session.rollback()
            flash("Erro: Já existe outro médico registado com este CRM.", "danger")
        except Exception as e:
            db.session.rollback()
            flash(f"Erro ao atualizar: {str(e)}", "danger")

    return render_template("editar_medico.html", medico=medico)


@app.route("/medicos/apagar/<int:id>", methods=["POST"])
@login_required
def apagar_medico(id):
    """Exclui um médico (somente perfil "medico", somente POST)."""
    if current_user.perfil != "medico":
        flash("Acesso negado.", "danger")
        return redirect(url_for("index"))

    medico = MedicoModel.query.get_or_404(id)
    try:
        db.session.delete(medico)
        db.session.commit()
        flash("Médico removido com sucesso!", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erro ao remover médico: {str(e)}", "danger")

    return redirect(url_for("medicos"))


# ==========================================
# EXAMES
# ==========================================

@app.route("/exames", methods=["GET", "POST"])
@login_required
def exames():
    """
    Lista (GET) e solicita (POST) exames.

    GET: o paciente vê só os próprios exames; admin e médico veem todos.
    POST: bloqueado para paciente. O exame é ligado ao paciente cujo CPF seja IGUAL ao
    informado — a comparação é exata, inclusive pontos e traço — e o nome do exame
    e o CPF são obrigatórios.
    """
    perfil = current_user.perfil
    usuario_logado = current_user.id

    if request.method == "POST":
        if perfil == "paciente":
            flash("Pacientes não têm permissão para solicitar exames.", "danger")
            return redirect(url_for("exames"))

        nome_exame = request.form.get("nome_exame", "").strip()
        cpf_paciente = request.form.get("cpf_paciente", "").strip()

        if not nome_exame or not cpf_paciente:
            flash("Preencha o nome do exame e o CPF do paciente.", "danger")
            return redirect(url_for("exames"))

        try:
            paciente_obj = PacienteModel.query.filter_by(cpf=cpf_paciente).first()
            if not paciente_obj:
                flash(
                    "Paciente não encontrado com o CPF informado para o exame.",
                    "danger",
                )
            else:
                novo_exame = ExameModel(
                    nome_exame=nome_exame, paciente_id=paciente_obj.id
                )
                db.session.add(novo_exame)
                db.session.commit()
                flash("Exame solicitado com sucesso!", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Erro: {str(e)}", "danger")

        return redirect(url_for("exames"))

    if perfil == "paciente":
        try:
            paciente_obj = PacienteModel.query.filter(
                (PacienteModel.cpf == usuario_logado)
                | (PacienteModel.id.like(usuario_logado))
            ).first()
            if paciente_obj:
                exames_lista = [
                    {"id": e.id, "nome_exame": e.nome_exame, "paciente": paciente_obj.cpf}
                    for e in paciente_obj.exames
                ]
            else:
                exames_lista = []
        except Exception:
            exames_lista = []
    else:
        todos = ExameModel.query.all()
        exames_lista = []
        for e in todos:
            p = PacienteModel.query.get(e.paciente_id)
            cpf_val = p.cpf if p else ""
            exames_lista.append({"id": e.id, "nome_exame": e.nome_exame, "paciente": cpf_val})

    return render_template("exames.html", exames=exames_lista, perfil=perfil)


@app.route("/exames/apagar/<int:id>", methods=["POST"])
@login_required
def apagar_exame(id):
    """Exclui um exame (admin e médico, somente POST). Paciente é barrado."""
    if current_user.perfil == "paciente":
        flash("Acesso negado.", "danger")
        return redirect(url_for("painel_paciente"))

    exame = ExameModel.query.get_or_404(id)
    try:
        db.session.delete(exame)
        db.session.commit()
        flash("Exame removido com sucesso!", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erro ao remover exame: {str(e)}", "danger")

    return redirect(url_for("exames"))


# ==========================================
# TRIAGEM E AJUDA
# ==========================================

@app.route("/ajuda")
@login_required
def ajuda():
    """
    Tela "Triagem & Ajuda": lista os registros da tabela registros_ajuda (somente
    consulta). Admin e médico acessam; paciente recebe 403 (bloqueio.html).
    """
    if current_user.perfil == "paciente":
        return render_template("bloqueio.html"), 403

    try:
        registros = AjudaModel.query.all()
    except Exception:
        registros = []

    return render_template("ajuda.html", registros=registros)


# ==========================================
# PESQUISA AVANÇADA
# ==========================================

@app.route("/busca")
@login_required
def busca():
    """
    Pesquisa geral (admin e médico), parâmetro ?q=termo. Procura, sem diferenciar
    maiúsculas, em: pacientes (nome, CPF), médicos (nome, CRM, especialidade) e
    exames (nome do exame). Sem termo, devolve a página sem resultados.
    """
    if current_user.perfil == "paciente":
        return redirect(url_for("login"))

    termo = request.args.get("q", "").strip()
    
    pacientes_encontrados = []
    medicos_encontrados = []
    exames_encontrados = []

    if termo:
        pacientes_encontrados = PacienteModel.query.filter(
            (PacienteModel.nome.ilike(f"%{termo}%")) | (PacienteModel.cpf.ilike(f"%{termo}%"))
        ).all()

        medicos_encontrados = MedicoModel.query.filter(
            (MedicoModel.nome.ilike(f"%{termo}%")) | 
            (MedicoModel.crm.ilike(f"%{termo}%")) | 
            (MedicoModel.especialidade.ilike(f"%{termo}%"))
        ).all()

        exames_encontrados = ExameModel.query.filter(
            ExameModel.nome_exame.ilike(f"%{termo}%")
        ).all()

    return render_template(
        "busca.html",
        termo=termo,
        pacientes=pacientes_encontrados,
        medicos=medicos_encontrados,
        exames=exames_encontrados
    )


# ==========================================
# TRATAMENTO DE ERROS
# ==========================================

@app.errorhandler(404)
def pagina_nao_encontrada(e):
    # PROBLEMA CONHECIDO: aqui a mensagem é enviada como "erro", mas erro.html lê a
    # variável "mensagem"; por isso o texto não aparece na tela.
    return render_template("erro.html", erro="Página não encontrada"), 404


# ==========================================
# EXECUÇÃO DO SERVIDOR
# ==========================================

if __name__ == "__main__":
    # Cria as tabelas que ainda não existem (não altera tabelas já criadas) e inicia
    # o servidor de desenvolvimento em modo debug (recarrega ao salvar arquivos).
    with app.app_context():
        db.create_all()
    app.run(debug=True)