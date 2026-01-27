# FastAPI Project

API REST desenvolvida com FastAPI, SQLAlchemy e PostgreSQL.

## Sobre o Projeto

Este projeto é uma API backend que fornece:

- **Autenticacao de usuarios** - Registro, login e gerenciamento de sessoes com JWT
- **Comentarios em pontos do mapa** - CRUD completo para comentarios geolocalizados
- **Logs de requisicoes** - Registro automatico de todas as requisicoes (visivel apenas para admins)

## Tecnologias

- **FastAPI** - Framework web moderno e de alta performance
- **SQLAlchemy 2.0** - ORM com suporte async
- **PostgreSQL** - Banco de dados relacional
- **Alembic** - Migrations do banco de dados
- **JWT** - Autenticacao via tokens
- **Docker** - Containerizacao da aplicacao
- **AWS** - Deploy em EC2 com CloudFront, ECR e RDS

## Endpoints

### Autenticacao (`/api/auth`)

| Metodo | Endpoint | Descricao |
|--------|----------|-----------|
| POST | `/register` | Registrar novo usuario |
| POST | `/login` | Fazer login (retorna token JWT) |
| GET | `/me` | Dados do usuario autenticado |
| GET | `/users` | Listar todos os usuarios |

### Comentarios no Mapa (`/api/map-point-comments`)

Todos os endpoints requerem autenticacao. Usuarios so podem ver/editar seus proprios comentarios.

| Metodo | Endpoint | Descricao |
|--------|----------|-----------|
| POST | `/` | Criar novo comentario |
| GET | `/` | Listar meus comentarios (paginado) |
| GET | `/{id}` | Buscar comentario por ID |
| PUT | `/{id}` | Atualizar comentario |
| DELETE | `/{id}` | Excluir comentario (soft delete) |

**Estrutura do comentario:**
```json
{
  "latitude": -8.0476,
  "longitude": -34.8770,
  "comment": "Texto do comentario"
}
```

### Logs (`/api/logs`)

| Metodo | Endpoint | Descricao |
|--------|----------|-----------|
| GET | `/requests` | Listar logs de requisicoes (apenas admin) |

## Desenvolvimento Local

```bash
# Instalar dependencias
pip install -e .

# Rodar servidor de desenvolvimento
uvicorn app.main:app --reload

# Rodar migrations
alembic upgrade head
```

## Estrutura do Projeto

```
app/
├── api/                  # Rotas/endpoints
│   ├── auth.py          # Autenticacao
│   ├── deps.py          # Dependencias (get_current_user, etc)
│   ├── health.py        # Health check
│   ├── logs.py          # Logs de requisicoes
│   └── map_point_comments.py  # Comentarios no mapa
├── core/                 # Configuracoes
│   ├── config.py        # Settings (env vars)
│   ├── database.py      # Conexao com banco
│   └── security.py      # JWT e hash de senha
├── middleware/           # Middlewares
│   └── request_logger.py
├── models/               # Modelos SQLAlchemy
│   ├── user.py
│   ├── request_log.py
│   └── map_point_comment.py
├── schemas/              # Schemas Pydantic
│   ├── auth.py
│   └── map_point_comment.py
└── main.py              # Aplicacao FastAPI
```
