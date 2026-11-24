from flask import Blueprint, jsonify, request # Blueprint é reponsavel por registrar os logs de backend (faz parte do flask)
from database import conectar_banco

autores_bp = Blueprint("autores", __name__)

@autores_bp.route("/autores", methods=["GET"]) # agora com autores_bp vai gerar um registro cache de logs
def listarautores():

    conexao = conectar_banco()

    autores = conexao.execute(
        """
        SELECT * FROM autores 
        ORDER BY id 
        """
    ).fetchall() # busca todos os itens do cadastro

    conexao.close()

    resultado = []

    for autor in autores:
        resultado.append({
            "id": autor["id"],
            "nome": autor["nome"],
            "nacionalidade": autor["nacionalidade"] # alt shift seta para baixo replica a linha
        })

    return jsonify(resultado)
