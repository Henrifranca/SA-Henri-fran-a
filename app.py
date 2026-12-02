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
app = Flask(__name__)
app.secret_key = "chave_secreta_hospital_segura"

# Configuração do Banco de Dados SQLite para salvar dentro da pasta 'banco de dados'
basedir = os.path.abspath(os.path.dirname(__file__))
db_dir = os.path.join(basedir, 'banco de dados')
if not os.path.exists(db_dir):
    os.makedirs(db_dir)

app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(db_dir, 'hospital.db')}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


# ==========================================
# MODELOS DO BANCO DE DADOS (SQL)
# ==========================================

class PacienteModel(db.Model):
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
    __tablename__ = "medicos"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    crm = db.Column(db.String(20), unique=True, nullable=False)
    especialidade = db.Column(db.String(50), nullable=False)


class ExameModel(db.Model):
    __tablename__ = "exames"

    id = db.Column(db.Integer, primary_key=True)
    nome_exame = db.Column(db.String(100), nullable=False)
    paciente_id = db.Column(
        db.Integer, db.ForeignKey("pacientes.id"), nullable=False
    )


class AjudaModel(db.Model):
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
    def __init__(self, id, perfil):
        self.id = id
        self.perfil = perfil


@login_manager.user_loader
def load_user(user_id):
    if "usuario" in session and session.get("usuario") == user_id:
        return UsuarioLogado(user_id, session.get("perfil"))
    return None


# ==========================================
# LOGIN E LOGOUT
# ==========================================

@app.route("/", methods=["GET", "POST"])
def login():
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
    if current_user.perfil == "paciente":
        flash("Acesso negado.", "danger")
        return redirect(url_for("painel_paciente"))

    paciente = PacienteModel.query.get_or_404(id)

    if request.method == "POST":
        paciente.nome = request.form.get("nome", "").strip()
        paciente.cpf = request.form.get("cpf", "").strip()
        idade_str = request.form.get("idade", "").strip()
        
        if current_user.perfil == "medico":
            paciente.doenca = request.form.get("doenca", "").strip()

        if not paciente.nome or not paciente.cpf or not idade_str:
            flash("Preencha todos os campos obrigatórios.", "danger")
            return redirect(url_for("editar_paciente", id=id))

        try:
            idade = int(idade_str)
            if idade <= 0 or idade > 120:
                flash("Erro: Insira uma idade válida entre 1 e 120 anos.", "danger")
                return redirect(url_for("editar_paciente", id=id))
            paciente.idade = idade
            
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


@app.route("/pacientes/apagar/<int:id>")
@login_required
def apagar_paciente(id):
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


@app.route("/medicos/apagar/<int:id>")
@login_required
def apagar_medico(id):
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


@app.route("/exames/apagar/<int:id>")
@login_required
def apagar_exame(id):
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
    return render_template("erro.html", erro="Página não encontrada"), 404


# ==========================================
# EXECUÇÃO DO SERVIDOR
# ==========================================

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)