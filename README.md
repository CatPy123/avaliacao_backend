# avaliacao_backend
Segunda parte disciplina Back-End
### Catarina Gomes de Moraes Jaensch de Lima

# API REST de Biblioteca

**Desenvolvido por:** Catarina Lima  
**Disciplina:** Desenvolvimento Back-End

API REST para gerenciamento de uma biblioteca desenvolvida em **Python**, **Flask**, **SQLite** e **JWT (Flask-JWT-Extended)**, organizada de forma modular com **Blueprints**, controle de acesso por perfil de usuário (`usuario` e `administrador`) e tratamento padronizado de erros HTTP.

---

## Estrutura do Projeto

```text
biblioteca_api/
├── app.py
├── database.py
├── biblioteca.db
├── requirements.txt
├── .gitignore
├── README.md
└── routes/
    ├── __init__.py
    ├── auth.py
    ├── autores.py
    └── livros.py
```

---

## Instalação e Execução

Clone o repositório e acesse a pasta do projeto:

```bash
git clone <URL_DO_REPOSITORIO>
cd biblioteca_api
```

Crie e ative um ambiente virtual (opcional, recomendado):

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute a aplicação (as tabelas do `biblioteca.db` são criadas automaticamente na inicialização):

```bash
python app.py
```

A API ficará disponível em `http://127.0.0.1:5000`.

---

## Rotas Disponíveis

### Sistema
- `GET /` — Informações básicas da API
- `GET /status` — Verificação de status da API

### Autenticação (`routes/auth.py`)
- `POST /cadastro` — Cadastrar usuário (`usuario` ou `administrador`) com senha criptografada (`generate_password_hash`)
- `POST /login` — Autenticar usuário e retornar token JWT
- `GET /perfil` — Consultar dados do perfil autenticado (requer JWT)
- `POST /logout` — Revogar token JWT atual (requer JWT)
- `PUT /alterar-senha` — Alterar senha do usuário autenticado (requer JWT)
- `GET /meu-acesso` — Consultar dados de acesso do usuário autenticado (requer JWT)
- `GET /administracao` — Rota exclusiva para administradores (requer JWT de administrador)

### Autores (`routes/autores.py`)
- `GET /autores` — Listar todos os autores (suporta filtros `?nome=` e `?nacionalidade=`)
- `GET /autores/<id>` — Consultar autor específico
- `GET /autores/<id>/livros` — Listar todos os livros de um autor
- `POST /autores` — Cadastrar autor (requer JWT de administrador)
- `PUT /autores/<id>` — Atualizar autor (requer JWT de administrador)
- `DELETE /autores/<id>` — Excluir autor (requer JWT de administrador)

### Livros (`routes/livros.py`)
- `GET /livros` — Listar todos os livros com dados do autor via JOIN (suporta filtros `?autor_id=`, `?titulo=` e `?ano=`)
- `GET /livros/<id>` — Consultar livro específico com dados do autor via JOIN
- `GET /livros/estatisticas` — Consultar estatísticas gerais do acervo
- `POST /livros` — Cadastrar livro vinculado a um autor existente (requer JWT de administrador)
- `PUT /livros/<id>` — Atualizar livro completo (requer JWT de administrador)
- `PATCH /livros/<id>` — Atualizar livro parcialmente (requer JWT de administrador)
- `DELETE /livros/<id>` — Excluir livro (requer JWT de administrador)

---

## Exemplos de JSON

### `POST /cadastro`
```json
{
  "nome": "nome-admin",
  "email": "admin@biblioteca.com",
  "senha": "senha123",
  "perfil": "administrador"
}
```

### `POST /login`
```json
{
  "email": "admin@biblioteca.com",
  "senha": "senha123"
}
```

### `POST /autores`
```json
{
  "nome": "autor1",
  "nacionalidade": "Brasileira"
}
```

### `POST /livros`
```json
{
  "titulo": "titulo1",
  "ano": 2001,
  "autor_id": 1
}
```

---

## Evidências dos Testes Obrigatórios

Os testes abaixo foram executados no Postman / Thunder Client demonstrando cenários de sucesso e de erro: *(Eles estão separados na pasta `testes_img`)*

- Cadastrar um autor (`POST /autores` -> `201 Created`)
- Consultar todos os autores (`GET /autores` -> `200 OK`)
- Consultar um autor pelo identificador (`GET /autores/1` -> `200 OK`)
- Atualizar um autor (`PUT /autores/1` -> `200 OK`)
- Excluir um autor (`DELETE /autores/2` -> `200 OK`)
- Cadastrar um livro relacionado a um autor (`POST /livros` -> `201 Created`)
- Consultar livros com informações dos autores (`GET /livros` -> `200 OK`)
- Atualizar um livro (`PUT /livros/1` -> `200 OK`)
- Excluir um livro (`DELETE /livros/1` -> `200 OK`)
- Cadastrar um usuário (`POST /cadastro` -> `201 Created`)
- Realizar login e obter o JWT (`POST /login` -> `200 OK`)
- Acessar `/perfil` com token válido (`GET /perfil` -> `200 OK`)
- Tentar acessar `/perfil` sem token (`GET /perfil` -> `401 Unauthorized`)
- Tentar cadastrar um livro como usuário comum (`POST /livros` -> `403 Forbidden`)
- Cadastrar um livro como administrador (`POST /livros` -> `201 Created`)
- Tentar consultar um registro inexistente (`GET /livros/999` ou `GET /autores/999` -> `404 Not Found`)
