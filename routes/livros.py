from flask import Blueprint, jsonify, abort # Blueprint é reponsavel por registrar os logs de backend (faz parte do flask)
from database import conectar_banco

livros_bp = Blueprint("livros", __name__)

@livros_bp.route("/livros", methods=["GET"]) # agora com livros_bp vai gerar um registro cache de logs
def listarlivros():

    conexao = conectar_banco()

    livros = conexao.execute(
        """
        SELECT livros.id, livros.titulo, livros.ano, livros.autorid, autores.nome AS autor,
        autores.nacionalidade
        FROM livros
        JOIN autores
        ON livros.autorid = autores.id
        ORDER BY livros.id
        """
    ).fetchall() # busca todos os itens do cadastro

    conexao.close()

    resultado = []

    for livro in livros:
        resultado.append({
            "id": livro["id"],
            "titulo": livro["titulo"],
            "ano": livro["ano"] # alt shift seta para baixo replica a linha
        })
    return jsonify(resultado)

@livros_bp.route("/livros/<int:id>", methods=["GET"]) # agora com livros_bp vai gerar um registro cache de logs
def buscarlivros(id):

    conexao = conectar_banco()
    
    livros = conexao.execute(
        "SELECT * FROM livros WHERE id = ?", (id,)
    ).fetchone() # busca todos os itens do cadastro

    if livro is None:
        abort(404)

    conexao.close()

    resultado = []

    for livro in livros:
        resultado.append({
            "id": livro["id"],
            "titulo": livro["titulo"],
            "ano": livro["ano"] # alt shift seta para baixo replica a linha
        }), 200
