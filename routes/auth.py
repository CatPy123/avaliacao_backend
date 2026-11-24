import sqlite3
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
)
from database import conectar_banco

auth_bp = Blueprint("auth", __name__)

PERFIS_PERMITIDOS = {"usuario", "admin", "administrador"}
PERFIS_ADMIN = {"admin", "administrador"}


@auth_bp.route("/cadastro", methods=["POST"])
def cadastrar_usuario():
    dados = request.get_json(silent=True)

    if not dados or not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON válido."}), 400

    nome = (dados.get("nome") or "").strip()
    email = (dados.get("email") or "").strip().lower()
    senha = dados.get("senha")
    perfil = (dados.get("perfil") or "usuario").strip().lower()

    if not nome or not email or not senha or not isinstance(senha, str):
        return jsonify({"erro": "Todos os campos (nome, email e senha) são obrigatórios."}), 400

    if "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({"erro": "Informe um e-mail válido."}), 400

    if len(senha.strip()) < 6:
        return jsonify({"erro": "A senha deve ter pelo menos 6 caracteres."}), 400

    if perfil not in PERFIS_PERMITIDOS:
        return jsonify({"erro": "Perfil inválido. Use 'usuario' ou 'admin'."}), 400

    senha_hash = generate_password_hash(senha)
    conexao = None

    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()
        cursor.execute(
            """
            INSERT INTO usuarios (nome, email, senha, perfil)
            VALUES (?, ?, ?, ?)
            """,
            (nome, email, senha_hash, perfil),
        )
        conexao.commit()

        return jsonify({
            "mensagem": "Usuário cadastrado com sucesso!",
            "usuario": {
                "id": cursor.lastrowid,
                "nome": nome,
                "email": email,
                "perfil": perfil,
            },
        }), 201

    except sqlite3.IntegrityError:
        if conexao:
            conexao.rollback()
        return jsonify({"erro": "Já existe um usuário cadastrado com este e-mail."}), 409

    except sqlite3.Error:
        if conexao:
            conexao.rollback()
        return jsonify({"erro": "Erro interno ao cadastrar usuário."}), 500

    finally:
        if conexao:
            conexao.close()


@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True)

    if not dados or not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON válido."}), 400

    email = (dados.get("email") or "").strip().lower()
    senha = dados.get("senha")

    if not email or not senha or not isinstance(senha, str):
        return jsonify({"erro": "Informe e-mail e senha."}), 400

    conexao = None
    try:
        conexao = conectar_banco()
        usuario = conexao.execute(
            "SELECT id, nome, email, senha, perfil FROM usuarios WHERE email = ?",
            (email,),
        ).fetchone()

        if usuario is None or not check_password_hash(usuario["senha"], senha):
            return jsonify({"erro": "Usuário ou senha inválidos."}), 401

        token = create_access_token(
            identity=str(usuario["id"]),
            additional_claims={"perfil": usuario["perfil"]},
        )

        return jsonify({
            "mensagem": "Login realizado com sucesso!",
            "token": token,
            "usuario": {
                "id": usuario["id"],
                "nome": usuario["nome"],
                "email": usuario["email"],
                "perfil": usuario["perfil"],
            },
        }), 200

    except sqlite3.Error:
        return jsonify({"erro": "Erro interno ao realizar login."}), 500

    finally:
        if conexao:
            conexao.close()


@auth_bp.route("/meu-acesso", methods=["GET"])
@jwt_required()
def meu_acesso():
    usuario_id = get_jwt_identity()
    conexao = None

    try:
        conexao = conectar_banco()
        usuario = conexao.execute(
            "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
            (usuario_id,),
        ).fetchone()

        if usuario is None:
            return jsonify({"erro": "Usuário não encontrado."}), 404

        return jsonify({
            "mensagem": "Acesso autorizado!",
            "usuario_id": str(usuario["id"]),
            "usuario": {
                "id": usuario["id"],
                "nome": usuario["nome"],
                "email": usuario["email"],
                "perfil": usuario["perfil"],
            },
        }), 200

    except sqlite3.Error:
        return jsonify({"erro": "Erro interno ao consultar dados do usuário."}), 500

    finally:
        if conexao:
            conexao.close()


@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()
def perfil():
    usuario_id = get_jwt_identity()
    return jsonify({
        "mensagem": "Acesso autorizado!",
        "usuario_id": usuario_id,
    }), 200


@auth_bp.route("/administracao", methods=["GET"])
@jwt_required()
def administracao():
    usuario_id = get_jwt_identity()
    conexao = None

    try:
        conexao = conectar_banco()
        usuario = conexao.execute(
            "SELECT id, nome, perfil FROM usuarios WHERE id = ?",
            (usuario_id,),
        ).fetchone()

        if usuario is None:
            return jsonify({"erro": "Usuário não encontrado."}), 404

        if usuario["perfil"].lower() not in PERFIS_ADMIN:
            return jsonify({"erro": "Acesso negado."}), 403

        return jsonify({
            "mensagem": "Bem-vindo à área administrativa!",
            "usuario": usuario["nome"],
            "perfil": usuario["perfil"],
        }), 200

    except sqlite3.Error:
        return jsonify({"erro": "Erro interno ao verificar permissões."}), 500

    finally:
        if conexao:
            conexao.close()
