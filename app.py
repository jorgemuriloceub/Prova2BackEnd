from flask import Flask, jsonify
from database import criar_tabelas
from routes.autores import autores_bp
from routes.livros import livros_bp
from routes.auth import auth_bp

def criar_app():
    app = Flask(__name__)
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "troque-esta-chave-em-producao")
    app.register_blueprint(autores_bp)
    app.register_blueprint(livros_bp)
    app.register_blueprint(auth_bp)

    @app.errorhandler(404)
    def nao_encontrado(erro):
        return jsonify({"erro": "Recurso ou rota não encontrado"}), 404

    @app.errorhandler(500)
    def erro_interno(erro):
        return jsonify({"erro": "Erro interno do servidor"}), 500

    @app.route("/")
    def inicio():
        return jsonify({"mensagem": "API da Biblioteca funcionando"}), 200

    return app

import os
criar_tabelas()
app = criar_app()

if __name__ == "__main__":
    app.run(debug=True)
