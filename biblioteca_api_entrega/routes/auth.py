from functools import wraps
from flask import Blueprint, jsonify, request, current_app, g
from database import conectar_banco
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
from datetime import datetime, timedelta, timezone

auth_bp = Blueprint("auth", __name__)

def token_obrigatorio(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        cabecalho = request.headers.get("Authorization", "")
        partes = cabecalho.split()
        if len(partes) != 2 or partes[0].lower() != "bearer":
            return jsonify({"erro": "Token ausente ou mal formatado"}), 401
        try:
            payload = jwt.decode(partes[1], current_app.config["JWT_SECRET_KEY"], algorithms=["HS256"])
            with conectar_banco() as con:
                usuario = con.execute("SELECT id, nome, email, perfil FROM usuarios WHERE id=?",
                                      (payload["sub"],)).fetchone()
            if usuario is None:
                return jsonify({"erro": "Usuário não encontrado"}), 401
            g.usuario = dict(usuario)
        except (jwt.InvalidTokenError, KeyError):
            return jsonify({"erro": "Token inválido ou expirado"}), 401
        return func(g.usuario, *args, **kwargs)
    return wrapper

def administrador_obrigatorio(func):
    @wraps(func)
    def wrapper(usuario, *args, **kwargs):
        if usuario["perfil"] != "administrador":
            return jsonify({"erro": "Acesso permitido somente a administradores"}), 403
        return func(usuario, *args, **kwargs)
    return wrapper

@auth_bp.post("/cadastro")
def cadastrar():
    dados = request.get_json(silent=True) or {}
    nome, email, senha = dados.get("nome"), dados.get("email"), dados.get("senha")
    if not all(isinstance(v, str) and v.strip() for v in (nome, email, senha)):
        return jsonify({"erro": "nome, email e senha são obrigatórios"}), 400
    # Para fins didáticos, o perfil pode ser informado; em produção, admin deve ser provisionado por processo seguro.
    perfil = dados.get("perfil", "usuario")
    if perfil not in ("usuario", "administrador"):
        return jsonify({"erro": "Perfil inválido"}), 400
    try:
        with conectar_banco() as con:
            cur = con.execute("INSERT INTO usuarios (nome,email,senha,perfil) VALUES (?,?,?,?)",
                              (nome.strip(), email.strip().lower(), generate_password_hash(senha), perfil))
            uid = cur.lastrowid
    except Exception:
        return jsonify({"erro": "E-mail já cadastrado ou dados inválidos"}), 409
    return jsonify({"mensagem": "Usuário cadastrado", "id": uid, "perfil": perfil}), 201

@auth_bp.post("/login")
def login():
    dados = request.get_json(silent=True) or {}
    email, senha = dados.get("email"), dados.get("senha")
    if not email or not senha:
        return jsonify({"erro": "Email e senha são obrigatórios"}), 400
    with conectar_banco() as con:
        usuario = con.execute("SELECT * FROM usuarios WHERE email=?", (email.strip().lower(),)).fetchone()
    if usuario is None or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "Credenciais inválidas"}), 401
    token = jwt.encode({
        "sub": str(usuario["id"]),
        "exp": datetime.now(timezone.utc) + timedelta(hours=2)
    }, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")
    return jsonify({"token": token, "tipo": "Bearer"}), 200

@auth_bp.get("/perfil")
@token_obrigatorio
def perfil(usuario):
    return jsonify(usuario), 200
