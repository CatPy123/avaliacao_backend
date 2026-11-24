import os
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from database import criar_tabelas
from routes.autores import autores_bp
from routes.livros import livros_bp
from routes.auth import auth_bp

app = Flask(__name__)

# Em produção, defina a variável de ambiente JWT_SECRET_KEY
app.config["JWT_SECRET_KEY"] = os.getenv(
    "JWT_SECRET_KEY",
    "chave-secreta-desenvolvimento",
)
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 3600

jwt = JWTManager(app)

app.register_blueprint(autores_bp)
app.register_blueprint(livros_bp)
app.register_blueprint(auth_bp)


@app.route("/status", methods=["GET"])
def verificacao():
    resposta = make_response(
        jsonify({
            "aviso": "API estável",
            "nivel": "OK",
        }),
        200,
    )
    resposta.headers["X-Status-API"] = "OK"
    return resposta


@app.errorhandler(400)
def erro_requisicao_invalida(erro):
    return jsonify({
        "erro": True,
        "mensagem": "Requisição inválida.",
        "status": 400,
    }), 400


@app.errorhandler(404)
def erro_de_rota(erro):
    return jsonify({
        "erro": True,
        "mensagem": "Rota ou recurso não encontrado.",
        "status": 404,
    }), 404


@app.errorhandler(405)
def erro_metodo_nao_permitido(erro):
    return jsonify({
        "erro": True,
        "mensagem": "Método HTTP não permitido para esta rota.",
        "status": 405,
    }), 405


@app.errorhandler(500)
def erro_interno(erro):
    return jsonify({
        "erro": True,
        "mensagem": "Erro interno no servidor.",
        "status": 500,
    }), 500


@jwt.unauthorized_loader
def token_ausente(motivo):
    return jsonify({
        "erro": True,
        "mensagem": "Token de autenticação ausente.",
        "status": 401,
    }), 401


@jwt.invalid_token_loader
def token_invalido(motivo):
    return jsonify({
        "erro": True,
        "mensagem": "Token de autenticação inválido.",
        "status": 401,
    }), 401


@jwt.expired_token_loader
def token_expirado(jwt_header, jwt_payload):
    return jsonify({
        "erro": True,
        "mensagem": "Token expirado. Faça login novamente.",
        "status": 401,
    }), 401


@app.route("/", methods=["GET"])
def inicio():
    return jsonify({
        "informacoes": "API de Biblioteca",
        "versao": "1.0",
    }), 200


@app.route("/status", methods=["GET"])
def verificacao():
    return jsonify({
        "aviso": "API estável",
        "nivel": "OK",
    }), 200


if __name__ == "__main__":
    criar_tabelas()
    app.run(debug=True)
