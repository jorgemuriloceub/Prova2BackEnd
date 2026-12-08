# Biblioteca API
Desenvolvido por Jorge Murilo Paiva dos Santos

API REST de biblioteca com Flask, SQLite, Blueprints e autenticação JWT.

## Instalação
```bash
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python app.py
```
A API inicia em `http://127.0.0.1:5000`. O banco `biblioteca.db` e as tabelas são criados automaticamente.

## Autenticação
- `POST /cadastro`: JSON `{ "nome":"Murilo", "email":"murilo@email.com", "senha":"123456" }`
- Para criar administrador no ambiente didático, acrescente `"perfil":"administrador"` ao JSON. Em produção, não permita que o próprio usuário escolha esse perfil.
- `POST /login`: JSON `{ "email":"murilo@email.com", "senha":"123456" }`
- Envie o token retornado no cabeçalho `Authorization: Bearer SEU_TOKEN`.
- `GET /perfil`: exige token.

## Autores
Todas as rotas de autores para escrita exigem JWT.
- GET `/autores` e GET `/autores/<id>`: consulta pública
- POST `/autores`: `{ "nome":"Machado de Assis", "nacionalidade":"Brasileira" }`
- PUT `/autores/<id>`: mesmos campos do cadastro
- DELETE `/autores/<id>`

## Livros
- GET `/livros` e GET `/livros/<id>`: consulta pública e inclui dados do autor via JOIN.
- POST `/livros`: `{ "titulo":"Dom Casmurro", "ano":1899, "autor_id":1 }`
- PUT `/livros/<id>`: mesmos campos do cadastro
- DELETE `/livros/<id>`
As operações de escrita de livros exigem token de administrador.

## Testes no Postman/Thunder Client
1. Cadastre um autor comum com token válido.
2. Consulte `GET /autores` e `GET /autores/1`.
3. Atualize com `PUT /autores/1` e exclua com `DELETE /autores/1` (não pode haver livros vinculados).
4. Cadastre um autor novamente para usar nos livros.
5. Cadastre um livro com token de usuário comum: esperado `403`.
6. Faça login como administrador e repita: esperado `201`.
7. Consulte `GET /livros`, atualize e exclua o livro como administrador.
8. Cadastre usuário e administrador, faça login e teste `GET /perfil` com token e sem token (esperado `200` e `401`).
9. Consulte um ID inexistente (esperado `404`).

## Códigos HTTP
`200` sucesso; `201` criado; `400` dados inválidos; `401` não autenticado; `403` sem permissão; `404` não encontrado; `409` conflito.
