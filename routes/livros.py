# Catarina Gomes de Moraes Jaensch de Lima
import sqlite3
from functools import wraps
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt
from database import conectar_banco

livros_bp = Blueprint("livros", __name__)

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
    autor_id = request.args.get("autor_id")
    titulo = _texto_limpo(request.args.get("titulo"))
    ano = request.args.get("ano")

    conexao = None
    try:
        conexao = conectar_banco()
        query = """
            SELECT
                livros.id,
                livros.titulo,
                livros.ano,
                livros.autor_id,
                autores.nome AS autor,
                autores.nacionalidade
            FROM livros
            JOIN autores ON livros.autor_id = autores.id
            WHERE 1 = 1
        """
        parametros = []

        if autor_id:
            autor_id_int = _extrair_inteiro_positivo(autor_id)
            if autor_id_int is None:
                return jsonify({"erro": "O parâmetro autor_id deve ser um número inteiro positivo."}), 400
            query += " AND livros.autor_id = ?"
            parametros.append(autor_id_int)

        if titulo:
            query += " AND livros.titulo LIKE ?"
            parametros.append(f"%{titulo}%")

        if ano:
            ano_int = _extrair_inteiro_positivo(ano)
            if ano_int is None:
                return jsonify({"erro": "O parâmetro ano deve ser um número inteiro positivo."}), 400
            query += " AND livros.ano = ?"
            parametros.append(ano_int)

        query += " ORDER BY livros.id"

        livros = conexao.execute(query, tuple(parametros)).fetchall()
        return jsonify([dict(livro) for livro in livros]), 200

    except sqlite3.Error:
        return jsonify({"erro": "Erro interno ao listar livros."}), 500

    finally:
        if conexao:
            conexao.close()


@livros_bp.route("/livros/estatisticas", methods=["GET"])
def estatisticas_livros():
    conexao = None
    try:
        conexao = conectar_banco()
        resumo = conexao.execute("""
            SELECT
                COUNT(*) AS total_livros,
                MIN(ano) AS ano_mais_antigo,
                MAX(ano) AS ano_mais_recente
            FROM livros
        """).fetchone()

        total_autores = conexao.execute(
            "SELECT COUNT(*) AS total FROM autores"
        ).fetchone()["total"]

        return jsonify({
            "total_livros": resumo["total_livros"],
            "total_autores": total_autores,
            "ano_mais_antigo": resumo["ano_mais_antigo"],
            "ano_mais_recente": resumo["ano_mais_recente"],
        }), 200

    except sqlite3.Error:
        return jsonify({"erro": "Erro interno ao consultar estatísticas."}), 500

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
                livros.autor_id,
                autores.nome AS autor,
                autores.nacionalidade
            FROM livros
            JOIN autores ON livros.autor_id = autores.id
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
@admin_required
def cadastrar_livro():
    dados = request.get_json(silent=True)

    if not dados or not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON válido."}), 400

    titulo = _texto_limpo(dados.get("titulo"))
    ano = dados.get("ano")
    autor_id = _extrair_inteiro_positivo(dados.get("autor_id"))

    if not titulo:
        return jsonify({"erro": "O campo titulo é obrigatório e não pode estar vazio."}), 400

    if autor_id is None:
        return jsonify({"erro": "O campo autor_id é obrigatório e deve ser um número inteiro positivo."}), 400

    ano_int = None
    if ano is not None and str(ano).strip() != "":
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
            "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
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
@admin_required
def atualizar_livro(id):
    dados = request.get_json(silent=True)

    if not dados or not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON válido."}), 400

    titulo = _texto_limpo(dados.get("titulo"))
    ano = dados.get("ano")
    autor_id = _extrair_inteiro_positivo(dados.get("autor_id"))

    if not titulo:
        return jsonify({"erro": "O campo titulo é obrigatório e não pode estar vazio."}), 400

    if autor_id is None:
        return jsonify({"erro": "O campo autor_id é obrigatório e deve ser um número inteiro positivo."}), 400

    ano_int = None
    if ano is not None and str(ano).strip() != "":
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
            "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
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


@livros_bp.route("/livros/<int:id>", methods=["PATCH"])
@admin_required
def atualizar_livro_parcial(id):
    dados = request.get_json(silent=True)

    if not dados or not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON válido."}), 400

    conexao = None
    try:
        conexao = conectar_banco()
        livro_atual = conexao.execute(
            "SELECT id, titulo, ano, autor_id FROM livros WHERE id = ?",
            (id,),
        ).fetchone()

        if livro_atual is None:
            return jsonify({"erro": "Livro não encontrado."}), 404

        novo_titulo = livro_atual["titulo"]
        novo_ano = livro_atual["ano"]
        novo_autor_id = livro_atual["autor_id"]

        if "titulo" in dados:
            novo_titulo = _texto_limpo(dados.get("titulo"))
            if not novo_titulo:
                return jsonify({"erro": "O campo titulo não pode estar vazio."}), 400

        if "ano" in dados:
            ano_valor = dados.get("ano")
            if ano_valor is None or str(ano_valor).strip() == "":
                novo_ano = None
            else:
                novo_ano = _extrair_inteiro_positivo(ano_valor)
                if novo_ano is None:
                    return jsonify({"erro": "O campo ano deve ser um número inteiro válido."}), 400

        if "autor_id" in dados:
            novo_autor_id = _extrair_inteiro_positivo(dados.get("autor_id"))
            if novo_autor_id is None:
                return jsonify({"erro": "O campo autor_id deve ser um número inteiro positivo."}), 400

        autor = conexao.execute(
            "SELECT id, nome FROM autores WHERE id = ?",
            (novo_autor_id,),
        ).fetchone()

        if autor is None:
            return jsonify({"erro": "Autor informado em autor_id não existe."}), 404

        conexao.execute(
            "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
            (novo_titulo, novo_ano, novo_autor_id, id),
        )
        conexao.commit()

        return jsonify({
            "mensagem": "Livro atualizado parcialmente com sucesso!",
            "livro": {
                "id": id,
                "titulo": novo_titulo,
                "ano": novo_ano,
                "autor_id": novo_autor_id,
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
@admin_required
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
