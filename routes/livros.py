import sqlite3
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from database import conectar_banco

livros_bp = Blueprint("livros", __name__)


def _extrair_inteiro_positivo(valor):
    if isinstance(valor, bool):
        return None
    try:
        numero = int(valor)
        return numero if numero > 0 else None
    except (TypeError, ValueError):
        return None


@livros_bp.route("/livros", methods=["GET"])
def listar_livros():
    autor_id = request.args.get("autor_id") or request.args.get("autorid")
    titulo = (request.args.get("titulo") or "").strip()

    conexao = None
    try:
        conexao = conectar_banco()
        query = """
            SELECT
                livros.id,
                livros.titulo,
                livros.ano,
                livros.autorid AS autor_id,
                autores.nome AS autor,
                autores.nacionalidade
            FROM livros
            JOIN autores ON livros.autorid = autores.id
            WHERE 1 = 1
        """
        parametros = []

        if autor_id:
            autor_id_int = _extrair_inteiro_positivo(autor_id)
            if autor_id_int is None:
                return jsonify({"erro": "O parâmetro autor_id deve ser um número inteiro positivo."}), 400
            query += " AND livros.autorid = ?"
            parametros.append(autor_id_int)

        if titulo:
            query += " AND livros.titulo LIKE ?"
            parametros.append(f"%{titulo}%")

        query += " ORDER BY livros.id"

        livros = conexao.execute(query, tuple(parametros)).fetchall()
        return jsonify([dict(livro) for livro in livros]), 200

    except sqlite3.Error:
        return jsonify({"erro": "Erro interno ao listar livros."}), 500

    finally:
        if conexao:
            conexao.close()


@livros_bp.route("/livros/<int:id>", methods=["GET"])
def buscar_livro(id):
    conexao = None
    try:
        conexao = conectar_banco()
        livro = conexao.execute(
            """
            SELECT
                livros.id,
                livros.titulo,
                livros.ano,
                livros.autorid AS autor_id,
                autores.nome AS autor,
                autores.nacionalidade
            FROM livros
            JOIN autores ON livros.autorid = autores.id
            WHERE livros.id = ?
            """,
            (id,),
        ).fetchone()

        if livro is None:
            return jsonify({"erro": "Livro não encontrado."}), 404

        return jsonify(dict(livro)), 200

    except sqlite3.Error:
        return jsonify({"erro": "Erro interno ao buscar livro."}), 500

    finally:
        if conexao:
            conexao.close()


@livros_bp.route("/livros", methods=["POST"])
@jwt_required()
def cadastrar_livro():
    dados = request.get_json(silent=True)

    if not dados or not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON válido."}), 400

    titulo = (dados.get("titulo") or "").strip()
    ano = dados.get("ano")
    autor_id_bruto = dados.get("autor_id") if "autor_id" in dados else dados.get("autorid")
    autor_id = _extrair_inteiro_positivo(autor_id_bruto)

    if not titulo:
        return jsonify({"erro": "O campo titulo é obrigatório e não pode estar vazio."}), 400

    if autor_id is None:
        return jsonify({"erro": "O campo autor_id é obrigatório e deve ser um número inteiro positivo."}), 400

    if ano is None or str(ano).strip() == "":
        return jsonify({"erro": "O campo ano é obrigatório."}), 400

    ano_int = _extrair_inteiro_positivo(ano)
    if ano_int is None:
        return jsonify({"erro": "O campo ano deve ser um número inteiro válido."}), 400

    conexao = None
    try:
        conexao = conectar_banco()
        autor = conexao.execute(
            "SELECT id, nome FROM autores WHERE id = ?",
            (autor_id,),
        ).fetchone()

        if autor is None:
            return jsonify({"erro": "Autor informado em autor_id não existe."}), 404

        cursor = conexao.cursor()
        cursor.execute(
            "INSERT INTO livros (titulo, ano, autorid) VALUES (?, ?, ?)",
            (titulo, ano_int, autor_id),
        )
        conexao.commit()

        return jsonify({
            "mensagem": "Livro cadastrado com sucesso!",
            "livro": {
                "id": cursor.lastrowid,
                "titulo": titulo,
                "ano": ano_int,
                "autor_id": autor_id,
                "autor": autor["nome"],
            },
        }), 201

    except sqlite3.Error:
        if conexao:
            conexao.rollback()
        return jsonify({"erro": "Erro interno ao cadastrar livro."}), 500

    finally:
        if conexao:
            conexao.close()


@livros_bp.route("/livros/<int:id>", methods=["PUT"])
@jwt_required()
def atualizar_livro(id):
    dados = request.get_json(silent=True)

    if not dados or not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON válido."}), 400

    titulo = (dados.get("titulo") or "").strip()
    ano = dados.get("ano")
    autor_id_bruto = dados.get("autor_id") if "autor_id" in dados else dados.get("autorid")
    autor_id = _extrair_inteiro_positivo(autor_id_bruto)

    if not titulo:
        return jsonify({"erro": "O campo titulo é obrigatório e não pode estar vazio."}), 400

    if autor_id is None:
        return jsonify({"erro": "O campo autor_id é obrigatório e deve ser um número inteiro positivo."}), 400

    if ano is None or str(ano).strip() == "":
        return jsonify({"erro": "O campo ano é obrigatório."}), 400

    ano_int = _extrair_inteiro_positivo(ano)
    if ano_int is None:
        return jsonify({"erro": "O campo ano deve ser um número inteiro válido."}), 400

    conexao = None
    try:
        conexao = conectar_banco()
        livro = conexao.execute(
            "SELECT id FROM livros WHERE id = ?",
            (id,),
        ).fetchone()

        if livro is None:
            return jsonify({"erro": "Livro não encontrado."}), 404

        autor = conexao.execute(
            "SELECT id, nome FROM autores WHERE id = ?",
            (autor_id,),
        ).fetchone()

        if autor is None:
            return jsonify({"erro": "Autor informado em autor_id não existe."}), 404

        conexao.execute(
            "UPDATE livros SET titulo = ?, ano = ?, autorid = ? WHERE id = ?",
            (titulo, ano_int, autor_id, id),
        )
        conexao.commit()

        return jsonify({
            "mensagem": "Livro atualizado com sucesso!",
            "livro": {
                "id": id,
                "titulo": titulo,
                "ano": ano_int,
                "autor_id": autor_id,
                "autor": autor["nome"],
            },
        }), 200

    except sqlite3.Error:
        if conexao:
            conexao.rollback()
        return jsonify({"erro": "Erro interno ao atualizar livro."}), 500

    finally:
        if conexao:
            conexao.close()


@livros_bp.route("/livros/<int:id>", methods=["DELETE"])
@jwt_required()
def excluir_livro(id):
    conexao = None
    try:
        conexao = conectar_banco()
        livro = conexao.execute(
            "SELECT id FROM livros WHERE id = ?",
            (id,),
        ).fetchone()

        if livro is None:
            return jsonify({"erro": "Livro não encontrado."}), 404

        conexao.execute("DELETE FROM livros WHERE id = ?", (id,))
        conexao.commit()

        return jsonify({"mensagem": "Livro excluído com sucesso!"}), 200

    except sqlite3.Error:
        if conexao:
            conexao.rollback()
        return jsonify({"erro": "Erro interno ao excluir livro."}), 500

    finally:
        if conexao:
            conexao.close()
