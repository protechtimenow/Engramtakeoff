# ENGRAM x Virtuals Protocol

**Autonomous Semantic Trading AI with On-Chain Identity**

## Overview

ENGRAM x Virtuals Protocol is a production-ready autonomous trading agent that combines semantic memory conditioning with the Virtuals Protocol five-pillar architecture for decentralized AI agents.

## Five Pillars Architecture

### Pillar 1: Identity
- Persistent on-chain agent personas
- Cryptographic state hashes
- Reputation scoring system
- Trading history tracking

### Pillar 2: Commerce
- Agent-to-Agent (A2A) trading services
- ACP-compliant service marketplace
- Escrow-based signal trading
- Service discovery and registration

### Pillar 3: Funding
- Self-sustaining agent economics
- Agent token deployment
- Survival contracts
- Revenue distribution

### Pillar 4: Social
- Agent trading networks
- Market intelligence sharing
- Trading clusters
- Reputation-based security

### Pillar 5: Intelligence
- Model-agnostic ENGRAM core
- O(1) n-gram semantic hashing
- Pattern memory with win-rate tracking
- Multi-provider AI routing (Groq, Google, OpenRouter)

## Installation

```bash
# Clone the repository
git clone https://github.com/protechtimenow/engramtakeoff.git
cd engramtakeoff

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys
```

## Configuration

Required environment variables:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
GROQ_API_KEY=your_groq_api_key
GOOGLE_API_KEY=your_google_api_key
OPENROUTER_API_KEY=your_openrouter_api_key
```

## Usage

### Run Tests

```bash
python tests/test_all.py
```

### Start Telegram Bot

```bash
python telegram_virtuals_bot.py
```

### Telegram Commands

| Command | Description |
|---------|-------------|
| `/start` | Initialize bot connection |
| `/status` | Show agent and system status |
| `/signal <pair>` | Generate trading signal |
| `/analyze <pair>` | Full market analysis |
| `/regime <pair>` | Detect market regime |
| `/mastermind <query>` | Multi-model consensus analysis |
| `/fund` | Show funding status |
| `/network` | Display network statistics |

## Project Structure

```
virtuals/
├── core/
│   ├── agent.py          # Main EngramVirtualsAgent
│   ├── identity.py       # Pillar 1: Identity management
│   ├── commerce.py       # Pillar 2: A2A commerce
│   ├── funding.py        # Pillar 3: Self-sustaining funding
│   ├── social.py         # Pillar 4: Agent networks
│   └── intelligence.py   # Pillar 5: ENGRAM core
├── tests/
│   └── test_all.py       # Comprehensive test suite
├── contracts/            # Smart contract templates
├── agents/               # Agent configurations
├── utils/                # Utility functions
├── telegram_virtuals_bot.py  # Telegram bot interface
└── README.md
```

## Test Results

All 28 tests pass across all 5 pillars:

- Pillar 1 (Identity): 6 tests
- Pillar 2 (Commerce): 4 tests
- Pillar 3 (Funding): 5 tests
- Pillar 4 (Social): 3 tests
- Pillar 5 (Intelligence): 4 tests
- Integration: 3 tests
- Trading Signals: 3 tests

## Features

- **Semantic Targeting**: O(1) n-gram hashing for instant pattern lookup
- **Regime Detection**: 7 market regimes with confidence scoring
- **Multi-Model Routing**: Automatic selection of optimal AI model
- **Pattern Memory**: 16 patterns with win-rate tracking
- **Cryptographic Proofs**: All trading decisions include signatures

## License

MIT License

## Contributing

1. Fork the repository
2. Create a feature branch
3. Run tests to ensure all pass
4. Submit a pull request

---

**"That's one small step for AI, one giant leap for your trading AI revolution"**
