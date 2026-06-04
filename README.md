# MiniMax Statusline

<!-- ENGLISH -->
Display **MiniMax Token Plan** token usage directly in your **Claude Code** statusline.

Shows in real time:
- **Conversation context** (context window usage)
- **5-hour cycle** (% used and time until reset)
- **Weekly cycle** (% used and time until reset)

![Statusline example](en.png)

## Requirements

- Python 3.10+
- [MiniMax Open Platform](https://platform.minimax.io) API key
- Claude Code CLI

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/juninhosal/minimax-claude-statusline.git
cd minimax-claude-statusline
```

### 2. Create the `.env` file

Copy the example and add your API key:

```bash
cp .env.example .env
```

Edit `.env`:
```env
MINIMAX_API_KEY=your_api_key_here
```

### 3. Install the package

```bash
pip install .
```

> Also works with `pip install -e .` for development mode installation.

### Build and distribution

To generate distribution files (wheel and tarball):

```bash
# Install build dependency
pip install build

# Generate packages
python3 -m build

# Install built package globally
pip install dist/minimax_statusline-1.0.0-py3-none-any.whl
```

Files generated in `dist/`:
- `minimax_statusline-1.0.0-py3-none-any.whl` - Wheel (fast installation)
- `minimax_statusline-1.0.0.tar.gz` - Source tarball

## Usage

### Check usage manually

```bash
# Uses default model (general)
minimax-statusline

# Specify a model
minimax-statusline general

# Or via environment variable
MINIMAX_MODEL=general minimax-statusline
```

Output:
```
[general] 5H:8% remaining until reset:2h30m | week:1% remaining until reset:26h30m
```

## Claude Code (Statusline) Integration

After installing the package, configure the statusline in Claude Code's settings file.

### Configuration file

Edit `C:\Users\YOUR_USER\.claude\settings.json`:

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://api.minimax.io/anthropic",
    "ANTHROPIC_AUTH_TOKEN": "your_token_here",
    "ANTHROPIC_MODEL": "general",
    "MINIMAX_API_KEY": "your_api_key_here",
    "MINIMAX_MODEL": "general"
  },
  "statusLine": {
    "type": "command",
    "command": "python -m minimax_statusline.statusline"
  }
}
```

### What the statusline shows

Line 1: Claude Code conversation context
```
general  Context |######----| 65% used
```

Line 2: MiniMax plan usage
```
[general] 5H:8% remaining until reset:2h30m | week:1% remaining until reset:26h30m
```

### Fields

| Field | Description |
|-------|-------------|
| `5H` | Percentage used in the rolling 5-hour cycle |
| `reset` | Time remaining until 5h cycle reset (displayed as `until reset`) |
| `week` | Percentage used in the weekly cycle |
| `reset` | Time remaining until weekly reset (displayed as `until reset`) |
| `Context` | Percentage of context window used in current conversation |

## Important: MiniMax only works on Claude Code CLI

This project is designed specifically for the **Claude Code CLI** (command-line interface).

MiniMax **does not work** on Claude Web, Claude Desktop, or any web/APP interface. This is because:

1. The `ANTHROPIC_BASE_URL` variable must point to MiniMax's API (`https://api.minimax.io/anthropic`)
2. Authentication via `ANTHROPIC_AUTH_TOKEN` uses MiniMax's API key
3. Claude Code allows configuring a custom `ANTHROPIC_BASE_URL`, unlike Claude Web/Desktop

**Compatibility:**
- [x] Claude Code CLI (Linux, macOS, Windows)
- [ ] Claude Web (does not support custom API base URL)
- [ ] Claude Desktop (does not support custom API base URL)

## How the MiniMax API Works

### Getting your API Key

1. Go to [MiniMax Open Platform](https://platform.minimax.io)
2. Navigate to **Account Management > API Keys**
3. Create a new key (choose the type according to your plan)

### Endpoint used

```
GET https://www.minimax.io/v1/token_plan/remains
Authorization: Bearer <MINIMAX_API_KEY>
```

### MiniMax Plans

| Plan | Description |
|-------|-------------|
| **Pay-as-you-go** | Charged by actual token usage. Key: `API Key` |
| **Token Plan** | Monthly/weekly token limit. Key: `Subscription Key` |

This project works with both. The `/token_plan/remains` endpoint returns Token Plan data.

### Supported models

Token plans are shared across all text models:

- `general` - All MiniMax text models (use as filter)
- `speech-2.8-hd`, `speech-2.8-turbo`, etc.
- `music-2.0`, `music-2.5+`, etc.
- `MiniMax-Hailuo-02-*` (video)
- `image-01`, `image-01-live`

The script filters by the model you are currently using.

## API Response Format

```json
{
  "model_remains": [{
    "model_name": "general",
    "current_interval_remaining_percent": 71,
    "current_weekly_remaining_percent": 71,
    "remains_time": 17000570,
    "weekly_remains_time": 290043970,
    "current_interval_total_count": 0,
    "current_interval_usage_count": 0,
    "current_weekly_total_count": 0,
    "current_weekly_usage_count": 0
  }],
  "base_resp": { "status_code": 0, "status_msg": "success" }
}
```

| Field | Description |
|-------|-------------|
| `current_interval_remaining_percent` | **Authoritative** percent of credits remaining in 5h cycle (used by the script) |
| `current_weekly_remaining_percent` | **Authoritative** percent of credits remaining in the weekly cycle (used by the script) |
| `remains_time` | Milliseconds until 5h cycle resets |
| `weekly_remains_time` | Milliseconds until weekly cycle resets |
| `current_interval_total_count` | Total credits in 5h cycle (often 0 for `general`; used as fallback) |
| `current_interval_usage_count` | Credits remaining in 5h cycle (often 0 for `general`; used as fallback) |
| `current_weekly_usage_count` | Credits remaining in weekly cycle (often 0 for `general`; used as fallback) |

## Tips

### Debugging authentication issues

```bash
# Direct curl test
curl -X GET "https://www.minimax.io/v1/token_plan/remains" \
  -H "Authorization: Bearer $MINIMAX_API_KEY" \
  -H "Content-Type: application/json"
```

If you receive `{"base_resp":{"status_code":1004,"status_msg":"cookie is missing, log in again"}}`, your API key may be a **Token Plan (Subscription) Key** that requires browser login. Use a **Secret Key** for pure API key authentication.

### View all available models

```bash
minimax-statusline 2>&1 | grep "Modelos disponiveis"
```

---

<!-- PORTUGUESE -->
Exibe o uso de tokens do **MiniMax Token Plan** diretamente na statusline do **Claude Code**.

![Statusline example](pt-BR.png)

Mostra em tempo real:
- **Contexto da conversa** (uso do context window)
- **Ciclo de 5 horas** (% usado e tempo para reiniciar)
- **Ciclo semanal** (% usado e tempo para reiniciar)

## Requisitos

- Python 3.10+
- Chave de API do [MiniMax Open Platform](https://platform.minimax.io)
- Claude Code CLI

## Instalacao

### 1. Clone o repositorio

```bash
git clone https://github.com/juninhosal/minimax-claude-statusline.git
cd minimax-claude-statusline
```

### 2. Crie o arquivo `.env`

Copie o exemplo e adicione sua API key:

```bash
cp .env.example .env
```

Edite o `.env`:
```env
MINIMAX_API_KEY=sua_chave_aqui
```

### 3. Instale o pacote

```bash
pip install .
```

> Tambem funciona com `pip install -e .` para instalacao em modo desenvolvimento.

### Build e distribuicao

Para gerar os arquivos de distribuicao ( wheel e tarball ):

```bash
# Instalar dependencia de build
pip install build

# Gerar os pacotes
python3 -m build

# Instalar o pacote built globalmente
pip install dist/minimax_statusline-1.0.0-py3-none-any.whl
```

Arquivos gerados em `dist/`:
- `minimax_statusline-1.0.0-py3-none-any.whl` - Wheel (instalacao rapida)
- `minimax_statusline-1.0.0.tar.gz` - Source tarball

## Uso

### Verificar uso manualmente

```bash
# Usa o modelo padrao (general)
minimax-statusline

# Especifica um modelo
minimax-statusline general

# Ou via variavel de ambiente
MINIMAX_MODEL=general minimax-statusline
```

Saida:
```
[general] 5H:8% restantes reiniciar:2h30m | semana:1% restantes reiniciar:26h30m
```

## Integracao com Claude Code (Statusline)

Apos instalar o pacote, configure a statusline no arquivo de configuracao do Claude Code.

### Arquivo de configuracao

Edite `C:\Users\SEU_USUARIO\.claude\settings.json`:

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://api.minimax.io/anthropic",
    "ANTHROPIC_AUTH_TOKEN": "seu_token_aqui",
    "ANTHROPIC_MODEL": "general",
    "MINIMAX_API_KEY": "sua_api_key_aqui",
    "MINIMAX_MODEL": "general"
  },
  "statusLine": {
    "type": "command",
    "command": "python -m minimax_statusline.statusline"
  }
}
```

### O que a statusline exibe

Linha 1: contexto da conversa do Claude Code
```
general  Context |######----| 65% used
```

Linha 2: uso do plano MiniMax
```
[general] 5H:8% restantes reiniciar:2h30m | semana:1% restantes reiniciar:26h30m
```

### Campos

| Campo | Descricao |
|-------|-----------|
| `5H` | Porcentagem usada no ciclo rolante de 5 horas |
| `reiniciar` | Tempo restante para o ciclo de 5h reiniciar |
| `semana` | Porcentagem usada no ciclo semanal |
| `reiniciar` | Tempo restante para o ciclo semanal reiniciar |
| `Context` | Porcentagem do context window ja usada na conversa atual |

## Importante: MiniMax so funciona no Claude Code CLI

Este projeto foi projetado especificamente para o **Claude Code CLI** (a interface de linha de comando).

O MiniMax **nao funciona** no Claude Web, Claude Desktop ou qualquer interface web/APP do Claude. Isso porque:

1. A variavel `ANTHROPIC_BASE_URL` precisa apontar para a API do MiniMax (`https://api.minimax.io/anthropic`)
2. A autenticacao via `ANTHROPIC_AUTH_TOKEN` usa a API key do MiniMax
3. O Claude Code permite configurar `ANTHROPIC_BASE_URL` customizado, diferente do Claude Web/Desktop

**Compatibilidade:**
- [x] Claude Code CLI (Linux, macOS, Windows)
- [ ] Claude Web (nao suporta API base URL customizada)
- [ ] Claude Desktop (nao suporta API base URL customizada)

## Como funciona a API do MiniMax

### Obtendo sua API Key

1. Acesse [MiniMax Open Platform](https://platform.minimax.io)
2. Va em **Account Management > API Keys**
3. Crie uma nova chave (escolha o tipo conforme seu plano)

### Endpoint utilizado

```
GET https://www.minimax.io/v1/token_plan/remains
Authorization: Bearer <MINIMAX_API_KEY>
```

### Planos do MiniMax

| Plano | Descricao |
|-------|-----------|
| **Pay-as-you-go** | Cobra por uso real de tokens. Chave: `API Key` |
| **Token Plan** | Limite mensal/semanal de tokens. Chave: `Subscription Key` |

Este projeto funciona com ambos. O endpoint `/token_plan/remains` retorna dados do Token Plan.

### Modelos suportados

O plano de tokens e compartilhado entre todos os modelos de texto:

- `general` - Todos os modelos de texto MiniMax (use como filtro)
- `speech-2.8-hd`, `speech-2.8-turbo`, etc.
- `music-2.0`, `music-2.5+`, etc.
- `MiniMax-Hailuo-02-*` (video)
- `image-01`, `image-01-live`

O script filtra pelo modelo que voce esta usando atualmente.

## Formato da resposta da API

```json
{
  "model_remains": [{
    "model_name": "general",
    "current_interval_total_count": 1500,
    "current_interval_usage_count": 119,
    "remains_time": 7200000,
    "current_weekly_total_count": 52500,
    "current_weekly_usage_count": 500,
    "weekly_remains_time": 90000000
  }],
  "base_resp": { "status_code": 0, "status_msg": "success" }
}
```

| Campo | Descricao |
|-------|-----------|
| `current_interval_total_count` | Total de creditos do ciclo de 5h |
| `current_interval_usage_count` | Creditos **restantes** no ciclo de 5h (apesar do nome, a API retorna o saldo restante, nao o consumido) |
| `remains_time` | Milissegundos ate o reset do ciclo de 5h |
| `current_weekly_total_count` | Total de creditos do ciclo semanal |
| `current_weekly_usage_count` | Creditos **restantes** na semana (mesma observacao sobre o nome do campo) |
| `weekly_remains_time` | Milissegundos ate o reset semanal |

## Dicas

### Depurar problemas de autenticacao

```bash
# Teste direto com curl
curl -X GET "https://www.minimax.io/v1/token_plan/remains" \
  -H "Authorization: Bearer $MINIMAX_API_KEY" \
  -H "Content-Type: application/json"
```

Se receber `{"base_resp":{"status_code":1004,"status_msg":"cookie is missing, log in again"}}`, sua API key pode ser do tipo **Token Plan (Subscription) Key** que exige login via browser. Use uma **Secret Key** para autenticacao puramente por API key.

### Ver todos os modelos disponiveis

```bash
minimax-statusline 2>&1 | grep "Modelos disponiveis"
```

## License

MIT
