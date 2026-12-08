from flask import Blueprint, jsonify, request
from database import conectar_banco
from routes.auth import token_obrigatorio, administrador_obrigatorio

livros_bp = Blueprint("livros", __name__)

SQL_LIVROS = """
SELECT l.id, l.titulo, l.ano, l.autor_id,
       a.nome AS autor_nome, a.nacionalidade AS autor_nacionalidade
FROM livros l JOIN autores a ON a.id = l.autor_id
"""

@livros_bp.get("/livros")
def listar_livros():
    with conectar_banco() as con:
        rows = con.execute(SQL_LIVROS + " ORDER BY l.id").fetchall()
    return jsonify([dict(r) for r in rows]), 200

@livros_bp.get("/livros/<int:id>")
def buscar_livro(id):
    with conectar_banco() as con:
        row = con.execute(SQL_LIVROS + " WHERE l.id=?", (id,)).fetchone()
    if row is None:
        return jsonify({"erro": "Livro não encontrado"}), 404
    return jsonify(dict(row)), 200

@livros_bp.post("/livros")
@token_obrigatorio
@administrador_obrigatorio
def criar_livro(usuario):
    dados = request.get_json(silent=True) or {}
    titulo, autor_id = dados.get("titulo"), dados.get("autor_id")
    if not isinstance(titulo, str) or not titulo.strip() or autor_id is None:
        return jsonify({"erro": "titulo e autor_id são obrigatórios"}), 400
    with conectar_banco() as con:
        autor = con.execute("SELECT id FROM autores WHERE id=?", (autor_id,)).fetchone()
        if autor is None:
            return jsonify({"erro": "Autor informado não existe"}), 400
        cur = con.execute("INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
                          (titulo.strip(), dados.get("ano"), autor_id))
        livro_id = cur.lastrowid
    return jsonify({"mensagem": "Livro cadastrado", "id": livro_id}), 201

@livros_bp.put("/livros/<int:id>")
@token_obrigatorio
@administrador_obrigatorio
def atualizar_livro(usuario, id):
    dados = request.get_json(silent=True) or {}
    titulo, autor_id = dados.get("titulo"), dados.get("autor_id")
    if not isinstance(titulo, str) or not titulo.strip() or autor_id is None:
        return jsonify({"erro": "titulo e autor_id são obrigatórios"}), 400
    with conectar_banco() as con:
        if con.execute("SELECT id FROM autores WHERE id=?", (autor_id,)).fetchone() is None:
            return jsonify({"erro": "Autor informado não existe"}), 400
        cur = con.execute("UPDATE livros SET titulo=?, ano=?, autor_id=? WHERE id=?",
                          (titulo.strip(), dados.get("ano"), autor_id, id))
        if cur.rowcount == 0:
            return jsonify({"erro": "Livro não encontrado"}), 404
    return jsonify({"mensagem": "Livro atualizado"}), 200

@livros_bp.delete("/livros/<int:id>")
@token_obrigatorio
@administrador_obrigatorio
def excluir_livro(usuario, id):
    with conectar_banco() as con:
        cur = con.execute("DELETE FROM livros WHERE id=?", (id,))
        if cur.rowcount == 0:
            return jsonify({"erro": "Livro não encontrado"}), 404
    return jsonify({"mensagem": "Livro excluído"}), 200
