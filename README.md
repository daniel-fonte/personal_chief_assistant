# Personal Chief

Assistente de cozinha construído com LangChain e LangGraph. O agente pesquisa receitas e informações nutricionais usando Tavily e extrai conteúdo de páginas com TinyFish. A aplicação oferece uma API HTTP com FastAPI, com cadastro de usuários em PostgreSQL e autenticação JWT, e um script de exemplo que executa uma pesquisa pelo terminal.

## Requisitos

- Python 3.10 ou superior
- Chaves de API da [Groq](https://console.groq.com/keys) e da [Tavily](https://app.tavily.com/home)
- Acesso ao TinyFish MCP com autenticação OAuth
- PostgreSQL. O `docker-compose.yml` do repositório sobe uma instância local com Docker

As dependências Python estão listadas em `requirements.txt`. O projeto usa os modelos Groq configurados em `app/agent/personal_chief_agent.py`.

## Configuração

No PowerShell, na raiz do repositório, crie e ative um ambiente virtual:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Crie o arquivo local de variáveis de ambiente a partir do exemplo:

```powershell
Copy-Item .env.example .env
```

Edite `.env` e informe as chaves, a conexão com o banco e a configuração do JWT:

```dotenv
TAVILY_API_KEY=sua-chave-tavily
GROQ_API_KEY=sua-chave-groq

# PostgreSQL
DB_HOST=localhost
DB_PORT=5432
DB_NAME=PersonalChiefAssistant
DB_USER=admin
DB_PASSWORD=sua-senha-do-banco

# Autenticação JWT
JWT_SECRET_KEY=uma-chave-secreta-longa
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=60

# Opcionais: tracing e observabilidade com LangSmith
LANGSMITH_TRACING=false
LANGSMITH_API_KEY=sua-chave-langsmith
LANGSMITH_PROJECT=personal-chief
```

`.env` é um arquivo local e não deve ser commitado. O exemplo versionado não contém credenciais reais.

Os valores `DB_*` do `.env.example` (`personal_chief`, `postgres`) não correspondem ao container do `docker-compose.yml`. Para usar o banco do Docker, mantenha `DB_NAME=PersonalChiefAssistant` e `DB_USER=admin`, como no exemplo acima.

`JWT_SECRET_KEY` é obrigatória para login e para as rotas autenticadas. Gere um valor aleatório com:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

`JWT_ALGORITHM` usa `HS256` por padrão, e `JWT_EXPIRE_MINUTES` define a validade do token (padrão: 60 minutos).

## Banco de dados

O `docker-compose.yml` sobe um PostgreSQL 18 na porta `5432`, com usuário `admin` e banco `PersonalChiefAssistant`. A senha é lida do arquivo `docker/postgres/postgres_password.txt`, e os dados ficam em `data/postgres`.

Crie o arquivo de senha (use a mesma senha em `DB_PASSWORD`) e inicie o container:

```powershell
New-Item -ItemType Directory -Force docker/postgres
Set-Content -NoNewline -Encoding ascii docker/postgres/postgres_password.txt "sua-senha-do-banco"
docker compose up -d
```

As tabelas são criadas automaticamente quando a API inicia.

## Executar a API

Com o ambiente virtual ativado, `.env` preenchido e o banco em execução, inicie o servidor na raiz do repositório:

```powershell
python -m app.api.main
```

Para desenvolvimento, com recarga automática ao salvar arquivos:

```powershell
uvicorn app.api.main:app --port 5000 --reload
```

A API estará em `http://127.0.0.1:5000`.

- Documentação interativa: `http://127.0.0.1:5000/docs`
- OpenAPI: `http://127.0.0.1:5000/openapi.json`
| Método | Rota | Autenticação | Descrição |
|--------|------|--------------|-----------|
| `POST` | `/users/` | Não | Cadastro de usuário |
| `POST` | `/auth/login` | Não | Login, retorna um token JWT |
| `GET` | `/users/me` | Bearer | Dados do usuário autenticado |
| `POST` | `/chat` | Bearer | Conversa com o agente |

A inicialização conecta-se ao banco e aos servidores MCP. Se algum deles estiver indisponível, a API não sobe.

O fluxo de uso é: cadastrar um usuário, fazer login para obter o token e enviá-lo no cabeçalho `Authorization: Bearer <token>` das rotas autenticadas.

### Cadastro de usuário

```powershell
$body = @{
  name = "Maria Silva"
  username = "mariasilva"
  password = "uma-senha-forte"
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:5000/users/" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

`name` e `username` exigem pelo menos 5 caracteres, e `password` aceita de 1 a 128. Campos extras são rejeitados. A senha é armazenada como hash Argon2id (via `pwdlib`), nunca em texto puro, e não aparece na resposta:

```json
{
  "id": 1,
  "name": "Maria Silva",
  "username": "mariasilva"
}
```

| Status | Situação |
|--------|----------|
| `201` | Usuário criado |
| `409` | `username` já está em uso |
| `422` | Corpo inválido |

### Login

```powershell
$body = @{
  username = "mariasilva"
  password = "uma-senha-forte"
} | ConvertTo-Json

$login = Invoke-RestMethod `
  -Uri "http://127.0.0.1:5000/auth/login" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body

$headers = @{ Authorization = "Bearer $($login.access_token)" }
```

Resposta:

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

`expires_in` está em segundos. Usuário inexistente e senha errada retornam o mesmo `401` (`Usuário ou senha inválidos.`), sem revelar qual dos dois falhou.

### Usuário autenticado

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:5000/users/me" -Headers $headers
```

Retorna `id`, `name` e `username` do dono do token. Token ausente, inválido, expirado ou de usuário removido retorna `401`.

### Conversa com o agente

Exemplo de requisição (usa o `$headers` do login):

```powershell
$body = @{
  message = "Sugira uma receita de lasanha à bolonhesa e informe os ingredientes."
  thread_id = "cozinha-1"
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:5000/chat" `
  -Method Post `
  -Headers $headers `
  -ContentType "application/json" `
  -Body $body
```

Formato da requisição:

```json
{
  "message": "Sugira uma receita de lasanha à bolonhesa.",
  "thread_id": "cozinha-1"
}
```

`message` e `thread_id` são obrigatórios e devem ser strings não vazias. `thread_id` aceita até 128 caracteres. A resposta contém o texto produzido pelo agente e o mesmo identificador:

```json
{
  "response": "...",
  "thread_id": "cozinha-1"
}
```

A conversa é isolada por usuário: internamente o `thread_id` vira `user:<id>:<thread_id>`, então dois usuários com o mesmo `thread_id` não compartilham histórico. O checkpoint atual é `InMemorySaver`: o histórico fica apenas na memória do processo e se perde quando a API reinicia.

O nome e o id do usuário autenticado são passados ao agente como contexto (`UserSchema`), e a ferramenta `get_username` permite ao agente consultar o nome de quem está conversando.

| Status | Situação |
|--------|----------|
| `200` | Resposta do agente |
| `401` | Token ausente ou inválido |
| `422` | Corpo inválido |
| `502` | Falha ao processar a mensagem no agente |

## Executar o exemplo de terminal

O script `scripts/run_agent.py` conecta-se aos servidores MCP, lista as ferramentas encontradas e executa uma solicitação de exemplo sobre lasanha:

```powershell
python -m scripts.run_agent
```

## Ferramentas e fluxo do agente

- **Tavily** pesquisa na web e encontra páginas relevantes. O wrapper limita cada execução a cinco pesquisas.
- **TinyFish** visita páginas e extrai o conteúdo solicitado. A conexão é feita pelo servidor MCP com OAuth.
- **`get_username`** retorna o nome do usuário autenticado, lido do contexto da requisição. Disponível apenas pela API.
- **Groq** fornece o modelo principal, o sumarizador e o seletor de ferramentas.

O prompt do agente instrui o fluxo de pesquisa a localizar páginas com Tavily e usar TinyFish para extrair seu conteúdo. Os modelos configurados atualmente são `openai/gpt-oss-120b`, `openai/gpt-oss-20b` e `qwen/qwen3.8-27b`.

## Estrutura do projeto

```text
.
├── app/
│   ├── agent/
│   │   └── personal_chief_agent.py    # Construção e configuração do agente
│   ├── api/
│   │   ├── dtos/                      # Contratos de entrada e saída (Pydantic)
│   │   │   ├── chat_dto.py
│   │   │   ├── login_dto.py
│   │   │   └── user_dto.py
│   │   ├── models/                    # Tabelas do banco (SQLModel)
│   │   │   └── user_model.py
│   │   ├── providers/                 # Conexão com o PostgreSQL
│   │   │   └── database_provider.py
│   │   ├── repositories/              # Acesso a dados
│   │   │   └── user_repository.py
│   │   ├── routes/                    # Rotas FastAPI
│   │   │   ├── auth_router.py
│   │   │   ├── chat_router.py
│   │   │   └── users_router.py
│   │   ├── services/                  # Regras de negócio
│   │   │   ├── auth_service.py
│   │   │   └── user_service.py
│   │   ├── deps.py                    # Dependências injetadas (sessão, services, usuário atual)
│   │   ├── lifespan.py                # Inicialização do banco, MCP e agente
│   │   └── main.py                    # Aplicação FastAPI
│   ├── context/                       # Contexto e estado por requisição
│   │   ├── search_context.py          # Contador de pesquisas Tavily
│   │   └── user_context.py            # Usuário autenticado repassado ao agente
│   ├── mcp/
│   │   └── connections.py             # Conexões com servidores MCP
│   ├── prompts/
│   │   └── personal_chief_prompt.py   # Prompts do sistema, seleção de ferramentas e resumo
│   └── tools/                         # Wrappers e controles das ferramentas
│       ├── tavily_tool.py
│       ├── tinyfish_tool.py
│       └── user_tool.py
├── docker/                            # Arquivos de suporte ao Docker (senha do Postgres)
├── scripts/
│   └── run_agent.py                   # Execução de exemplo pelo terminal
├── config.py                          # Leitura de variáveis de ambiente obrigatórias
├── .env.example                       # Modelo de variáveis de ambiente
├── docker-compose.yml
├── langgraph.json                     # Configuração do LangGraph CLI
└── requirements.txt
```

Os arquivos seguem o sufixo da pasta em que estão: `*_dto.py`, `*_model.py`, `*_provider.py`, `*_repository.py`, `*_router.py`, `*_service.py`, `*_context.py`, `*_tool.py`, `*_prompt.py` e `*_agent.py`.

Cada requisição recebe sua própria sessão de banco via `Depends`, e as camadas recebem suas dependências pelo construtor: rota → service → repository. As rotas protegidas usam a dependência `CurrentUserDep`, que valida o token Bearer e carrega o usuário.

## LangGraph CLI

`langgraph.json` contém uma referência a `STUDIO_AGENT`, mas esse objeto não está definido atualmente em `app/agent/personal_chief_agent.py`. Por isso, a configuração ainda não pode ser iniciada pelo LangGraph CLI. A API FastAPI e o script de terminal são os caminhos de execução disponíveis no código atual.

## Solução de problemas

- **Variável de ambiente ausente:** confirme que `.env` existe na raiz e contém `TAVILY_API_KEY` e `GROQ_API_KEY` válidas.
- **`Missing required database environment variables`:** faltam variáveis `DB_*` no `.env`.
- **Falha ao conectar no banco:** confirme que o container está rodando (`docker compose ps`) e que `DB_USER`, `DB_NAME` e `DB_PASSWORD` coincidem com o `docker-compose.yml` e o arquivo de senha.
- **`Missing required environment variable: JWT_SECRET_KEY`:** defina `JWT_SECRET_KEY` no `.env`. Sem ela, o login e as rotas autenticadas falham.
- **`401` nas rotas autenticadas:** envie o cabeçalho `Authorization: Bearer <token>`. Se o token expirou, faça login de novo. Tokens emitidos antes de trocar `JWT_SECRET_KEY` deixam de valer.
- **Falha na inicialização ou ferramenta MCP indisponível:** verifique a conectividade com os servidores Tavily e TinyFish e a autenticação OAuth do TinyFish.
- **Erro 502 em `/chat`:** a API não conseguiu completar a chamada ao agente. Confira os logs do servidor, as chaves e a disponibilidade dos serviços externos.
- **PowerShell bloqueia a ativação do ambiente virtual:** se a política local impedir `Activate.ps1`, execute os comandos usando o interpretador do ambiente diretamente, por exemplo `\.venv\Scripts\python.exe -m pip install -r requirements.txt` e `\.venv\Scripts\python.exe -m uvicorn app.api.main:app --port 5000 --reload`.
