# Catarina Gomes de Moraes Jaensch de Lima
import sqlite3
from functools import wraps
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt
from database import conectar_banco

autores_bp = Blueprint("autores", __name__)

PERFIS_ADMIN = {"admin", "administrador"}


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        claims = get_jwt()
        perfil = str(claims.get("perfil", "")).strip().lower()

        if perfil not in PERFIS_ADMIN:
            return jsonify({
                "erro": "Acesso negado. Apenas administradores podem realizar esta operação."
            }), 403

        return fn(*args, **kwargs)

    return wrapper


def _texto_limpo(valor):
    return valor.strip() if isinstance(valor, str) else ""


@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    nome = _texto_limpo(request.args.get("nome"))
    nacionalidade = _texto_limpo(request.args.get("nacionalidade"))

    conexao = None
    try:
        conexao = conectar_banco()
        query = "SELECT id, nome, nacionalidade FROM autores WHERE 1 = 1"
        parametros = []

        if nome:
            query += " AND nome LIKE ?"
            parametros.append(f"%{nome}%")

        if nacionalidade:
            query += " AND nacionalidade LIKE ?"
            parametros.append(f"%{nacionalidade}%")

        query += " ORDER BY id"

        autores = conexao.execute(query, tuple(parametros)).fetchall()
        return jsonify([dict(autor) for autor in autores]), 200

    except sqlite3.Error:
        return jsonify({"erro": "Erro interno ao listar autores."}), 500

    finally:
        if conexao:
            conexao.close()


@autores_bp.route("/autores/<int:id>", methods=["GET"])
def buscar_autor(id):
    conexao = None
    try:
        conexao = conectar_banco()
        autor = conexao.execute(
            "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
            (id,),
        ).fetchone()

        if autor is None:
            return jsonify({"erro": "Autor não encontrado."}), 404

        return jsonify(dict(autor)), 200

    except sqlite3.Error:
        return jsonify({"erro": "Erro interno ao buscar autor."}), 500

    finally:
        if conexao:
            conexao.close()


@autores_bp.route("/autores/<int:id>/livros", methods=["GET"])
def listar_livros_do_autor(id):
    conexao = None
    try:
        conexao = conectar_banco()
        autor = conexao.execute(
            "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
            (id,),
        ).fetchone()

        if autor is None:
            return jsonify({"erro": "Autor não encontrado."}), 404

        livros = conexao.execute(
            "SELECT id, titulo, ano, autor_id AS autor_id FROM livros WHERE autor_id = ? ORDER BY id",
            (id,),
        ).fetchall()

        return jsonify({
            "autor": dict(autor),
            "total_livros": len(livros),
            "livros": [dict(livro) for livro in livros],
        }), 200

    except sqlite3.Error:
        return jsonify({"erro": "Erro interno ao listar livros do autor."}), 500

    finally:
        if conexao:
            conexao.close()


@autores_bp.route("/autores", methods=["POST"])
@admin_required
def cadastrar_autor():
    dados = request.get_json(silent=True)

    if not dados or not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON válido."}), 400

    nome = _texto_limpo(dados.get("nome"))
    nacionalidade = _texto_limpo(dados.get("nacionalidade"))

    if not nome:
        return jsonify({"erro": "O campo nome é obrigatório."}), 400

    conexao = None
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()
        cursor.execute(
            "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
            (nome, nacionalidade),
        )
        conexao.commit()

        return jsonify({
            "mensagem": "Autor cadastrado com sucesso!",
            "autor": {
                "id": cursor.lastrowid,
                "nome": nome,
                "nacionalidade": nacionalidade,
            },
        }), 201

    except sqlite3.Error:
        if conexao:
            conexao.rollback()
        return jsonify({"erro": "Erro interno ao cadastrar autor."}), 500

    finally:
        if conexao:
            conexao.close()


@autores_bp.route("/autores/<int:id>", methods=["PUT"])
@admin_required
def atualizar_autor(id):
    dados = request.get_json(silent=True)

    if not dados or not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON válido."}), 400

    nome = _texto_limpo(dados.get("nome"))
    nacionalidade = _texto_limpo(dados.get("nacionalidade"))

    if not nome:
        return jsonify({"erro": "O campo nome é obrigatório."}), 400

    conexao = None
    try:
        conexao = conectar_banco()
        autor = conexao.execute(
            "SELECT id FROM autores WHERE id = ?",
            (id,),
        ).fetchone()

        if autor is None:
            return jsonify({"erro": "Autor não encontrado."}), 404

        conexao.execute(
            "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
            (nome, nacionalidade, id),
        )
        conexao.commit()

        return jsonify({
            "mensagem": "Autor atualizado com sucesso!",
            "autor": {
                "id": id,
                "nome": nome,
                "nacionalidade": nacionalidade,
            },
        }), 200

    except sqlite3.Error:
        if conexao:
            conexao.rollback()
        return jsonify({"erro": "Erro interno ao atualizar autor."}), 500

    finally:
        if conexao:
            conexao.close()


@autores_bp.route("/autores/<int:id>", methods=["DELETE"])
@admin_required
def excluir_autor(id):
    conexao = None
    try:
        conexao = conectar_banco()
        autor = conexao.execute(
            "SELECT id FROM autores WHERE id = ?",
            (id,),
        ).fetchone()

        if autor is None:
            return jsonify({"erro": "Autor não encontrado."}), 404

        conexao.execute("DELETE FROM autores WHERE id = ?", (id,))
        conexao.commit()

        return jsonify({"mensagem": "Autor excluído com sucesso!"}), 200

    except sqlite3.IntegrityError:
        if conexao:
            conexao.rollback()
        return jsonify({
            "erro": "Não é possível excluir o autor pois existem livros vinculados a ele."
        }), 409

    except sqlite3.Error:
        if conexao:
            conexao.rollback()
        return jsonify({"erro": "Erro interno ao excluir autor."}), 500

    finally:
        if conexao:
            conexao.close()
            
