import sqlite3
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from database import conectar_banco

autores_bp = Blueprint("autores", __name__)


@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    conexao = None
    try:
        conexao = conectar_banco()
        autores = conexao.execute(
            "SELECT id, nome, nacionalidade FROM autores ORDER BY id"
        ).fetchall()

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


@autores_bp.route("/autores", methods=["POST"])
@jwt_required()
def cadastrar_autor():
    dados = request.get_json(silent=True)

    if not dados or not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON válido."}), 400

    nome = (dados.get("nome") or "").strip()
    nacionalidade = (dados.get("nacionalidade") or "").strip()

    if not nome or not nacionalidade:
        return jsonify({"erro": "Os campos nome e nacionalidade são obrigatórios."}), 400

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
@jwt_required()
def atualizar_autor(id):
    dados = request.get_json(silent=True)

    if not dados or not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON válido."}), 400

    nome = (dados.get("nome") or "").strip()
    nacionalidade = (dados.get("nacionalidade") or "").strip()

    if not nome or not nacionalidade:
        return jsonify({"erro": "Os campos nome e nacionalidade são obrigatórios."}), 400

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
@jwt_required()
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
