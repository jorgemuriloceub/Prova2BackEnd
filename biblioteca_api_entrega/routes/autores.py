from flask import Blueprint, jsonify, request
from database import conectar_banco
from routes.auth import token_obrigatorio

autores_bp = Blueprint("autores", __name__)

@autores_bp.get("/autores")
def listar_autores():
    with conectar_banco() as con:
        rows = con.execute("SELECT * FROM autores ORDER BY id").fetchall()
    return jsonify([dict(r) for r in rows]), 200

@autores_bp.get("/autores/<int:id>")
def buscar_autor(id):
    with conectar_banco() as con:
        row = con.execute("SELECT * FROM autores WHERE id=?", (id,)).fetchone()
    if row is None:
        return jsonify({"erro": "Autor não encontrado"}), 404
    return jsonify(dict(row)), 200

@autores_bp.post("/autores")
@token_obrigatorio
def criar_autor(usuario):
    dados = request.get_json(silent=True) or {}
    nome = dados.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        return jsonify({"erro": "O campo nome é obrigatório"}), 400
    with conectar_banco() as con:
        cur = con.execute("INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
                          (nome.strip(), dados.get("nacionalidade")))
        autor_id = cur.lastrowid
    return jsonify({"mensagem": "Autor cadastrado", "id": autor_id}), 201

@autores_bp.put("/autores/<int:id>")
@token_obrigatorio
def atualizar_autor(usuario, id):
    dados = request.get_json(silent=True) or {}
    nome = dados.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        return jsonify({"erro": "O campo nome é obrigatório"}), 400
    with conectar_banco() as con:
        cur = con.execute("UPDATE autores SET nome=?, nacionalidade=? WHERE id=?",
                          (nome.strip(), dados.get("nacionalidade"), id))
        if cur.rowcount == 0:
            return jsonify({"erro": "Autor não encontrado"}), 404
    return jsonify({"mensagem": "Autor atualizado"}), 200

@autores_bp.delete("/autores/<int:id>")
@token_obrigatorio
def excluir_autor(usuario, id):
    with conectar_banco() as con:
        try:
            cur = con.execute("DELETE FROM autores WHERE id=?", (id,))
        except Exception:
            return jsonify({"erro": "Não é possível excluir autor que possui livros"}), 409
        if cur.rowcount == 0:
            return jsonify({"erro": "Autor não encontrado"}), 404
    return jsonify({"mensagem": "Autor excluído"}), 200
