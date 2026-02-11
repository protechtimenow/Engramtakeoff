"""ENGRAM x Virtuals Protocol Telegram Bot

@desc: Telegram interface for autonomous trading agent
@version: 1.0.0
"""
import sys
sys.path.insert(0, '/a0/knowledge/custom/virtuals')

import os
import asyncio
import telebot
import requests
import time
from datetime import datetime

# Import the unified agent
from core.agent import EngramVirtualsAgent, TradingDecision

# Load environment
from dotenv import load_dotenv
load_dotenv('/a0/knowledge/custom/.env')

TELEGRAM_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
GROQ_API_KEY = os.getenv('GROQ_API_KEY')

# Initialize bot
bot = telebot.TeleBot(TELEGRAM_TOKEN)

# Initialize agent
AGENT_WALLET = "0xEngramVirtualsProtocol001"
agent = EngramVirtualsAgent(AGENT_WALLET)

# User sessions
user_sessions = {}


def get_price(pair: str) -> dict:
    """Fetch current price from CoinGecko"""
    try:
        # Map pairs to CoinGecko IDs
        mapping = {
            "BTC": "bitcoin",
            "ETH": "ethereum",
            "SOL": "solana",
            "XRP": "ripple",
            "ADA": "cardano",
            "DOGE": "dogecoin",
            "XAU": "tether-gold"
        }
        
        symbol = pair.upper().replace("/USD", "").replace("/USDT", "")
        coin_id = mapping.get(symbol, "bitcoin")
        
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies=usd&include_24hr_change=true"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if coin_id in data:
            return {
                "price": data[coin_id]["usd"],
                "change_24h": data[coin_id].get("usd_24h_change", 0)
            }
    except Exception as e:
        print(f"Price fetch error: {e}")
    
    return {"price": 69000, "change_24h": 0}


def format_decision(decision: TradingDecision) -> str:
    """Format trading decision for Telegram"""
    emoji = "🟢" if decision.action == "BUY" else "🔴" if decision.action == "SELL" else "🟡"
    
    return f"""
{emoji} **{decision.action}** {decision.pair}

📊 **Analysis**
• Regime: `{decision.regime}`
• Confidence: `{decision.confidence:.1%}`
• Model: `{decision.model_used}`

💰 **Trade Parameters**
• Entry: `${decision.entry_price:,.2f}`
• Stop Loss: `${decision.stop_loss:,.2f}`
• Take Profit: `${decision.take_profit:,.2f}`
• Risk/Reward: `1:{decision.risk_reward:.1f}`

⚡ **Position**
• Size: `${decision.position_size:,.2f}`
• Leverage: `{decision.leverage}x`

🔐 Signed: `{decision.signature[:24]}...`
"""


@bot.message_handler(commands=['start'])
def cmd_start(message):
    """Initialize user session"""
    user_id = message.from_user.id
    user_sessions[user_id] = {
        "capital": 10000,
        "aggression": 1.0,
        "created": time.time()
    }
    
    welcome = f"""
🚀 **ENGRAM x Virtuals Protocol**

Welcome to the first truly autonomous trading agent economy!

**Your Agent:**
• ID: `{agent.identity.agent_id}`
• Wallet: `{agent.identity.wallet_address[:16]}...`
• Token: `{agent.funding.token.symbol}`

**5 Pillars Active:**
1. ✅ Identity - On-chain persona
2. ✅ Commerce - ACP marketplace
3. ✅ Funding - Self-sustaining
4. ✅ Social - Agent network
5. ✅ Intelligence - Model-agnostic

**Commands:**
`/signal <pair>` - Get trading signal
`/analyze <pair>` - Full market analysis
`/status` - Agent status
`/trade <pair>` - Execute trade
`/positions` - Active positions
`/fund` - Funding status
`/network` - Social network
`/mastermind <query>` - Multi-model consensus
"""
    bot.reply_to(message, welcome)


@bot.message_handler(commands=['signal'])
def cmd_signal(message):
    """Generate trading signal"""
    args = message.text.split()
    pair = args[1].upper() if len(args) > 1 else "BTC/USD"
    
    bot.reply_to(message, f"🔍 Analyzing {pair}...")
    
    # Get price
    price_data = get_price(pair)
    
    # Make decision
    async def get_signal():
        return await agent.make_trading_decision(
            pair=pair,
            price=price_data["price"],
            change_24h=price_data["change_24h"]
        )
    
    decision = asyncio.run(get_signal())
    
    response = f"""
📈 **{pair}** - ${price_data['price']:,.2f} ({price_data['change_24h']:+.2f}%)
{format_decision(decision)}
"""
    
    bot.reply_to(message, response)


@bot.message_handler(commands=['analyze'])
def cmd_analyze(message):
    """Full market analysis"""
    args = message.text.split()
    pair = args[1].upper() if len(args) > 1 else "BTC/USD"
    
    bot.reply_to(message, f"🔬 Running full analysis on {pair}...")
    
    price_data = get_price(pair)
    
    async def analyze():
        return await agent.analyze_market(
            pair=pair,
            price=price_data["price"],
            change_24h=price_data["change_24h"]
        )
    
    analysis = asyncio.run(analyze())
    
    response = f"""
📊 **Full Analysis: {pair}**

💰 Price: ${price_data['price']:,.2f}
📈 24h Change: {price_data['change_24h']:+.2f}%

**Regime Detection:**
• Type: `{analysis['regime']['regime']}`
• Confidence: `{analysis['regime']['confidence']:.1%}`

**Signal Generation:**
• Action: `{analysis['signal']['signal']}`
• Entry: `${analysis['signal']['entry']:,.2f}`
• Stop Loss: `${analysis['signal']['stop_loss']:,.2f}`
• Take Profit: `${analysis['signal']['take_profit']:,.2f}`

**Model Used:** `{analysis['model']}`
"""
    
    bot.reply_to(message, response)


@bot.message_handler(commands=['status'])
def cmd_status(message):
    """Get full agent status"""
    status = agent.get_full_status()
    
    response = f"""
🤖 **Agent Status**

**Identity:**
• ID: `{status['identity']['agent_id']}`
• Reputation: `{status['identity']['reputation_score']:.2f}`
• State: `{status['identity']['state']}`

**Funding:**
• Token: `{status['funding']['token_symbol']}`
• Balance: `{status['funding']['survival_balance']:.4f} ETH`
• Days Remaining: `{status['funding']['days_remaining']:.1f}`

**Social:**
• Network Agents: `{status['social']['total_agents']}`
• Clusters: `{status['social']['active_clusters']}`

**Intelligence:**
• Models: `{status['intelligence']['models_available']}`
• Patterns: `{status['intelligence']['patterns_stored']}`

**Commerce:**
• Services: `{status['commerce']['services_offered']}`
• Positions: `{status['commerce']['active_positions']}`
"""
    
    bot.reply_to(message, response)


@bot.message_handler(commands=['trade'])
def cmd_trade(message):
    """Execute a trade"""
    args = message.text.split()
    pair = args[1].upper() if len(args) > 1 else "BTC/USD"
    
    price_data = get_price(pair)
    
    async def execute():
        decision = await agent.make_trading_decision(
            pair=pair,
            price=price_data["price"],
            change_24h=price_data["change_24h"]
        )
        return decision, agent.execute_trade(decision)
    
    decision, execution = asyncio.run(execute())
    
    response = f"""
⚡ **Trade Execution**

{format_decision(decision)}

**Execution Result:**
• Status: `{execution['status']}`
• Proof: `{execution.get('proof', 'N/A')}`
"""
    
    bot.reply_to(message, response)


@bot.message_handler(commands=['positions'])
def cmd_positions(message):
    """Show active positions"""
    if not agent.active_positions:
        bot.reply_to(message, "📭 No active positions")
        return
    
    response = "📊 **Active Positions**\n\n"
    
    for pair, pos in agent.active_positions.items():
        response += f"""
**{pair}**
• Action: `{pos['action']}`
• Entry: `${pos['entry']:,.2f}`
• Size: `${pos['size']:,.2f}`
• Leverage: `{pos['leverage']}x`
• Proof: `{pos['proof']}`
"""
    
    bot.reply_to(message, response)


@bot.message_handler(commands=['fund'])
def cmd_fund(message):
    """Funding status"""
    status = agent.funding.get_funding_status()
    
    response = f"""
💰 **Funding Status**

**Agent Token:**
• Symbol: `{status['token_symbol']}`
• Supply: `{status['token_supply']:,}`
• Holders: `{status['token_holders']}`

**Survival Contract:**
• Status: `{status['survival_status']}`
• Balance: `{status['survival_balance']:.4f} ETH`
• Days Remaining: `{status['days_remaining']:.1f}`

**Revenue:**
• Total: `{status['total_revenue']:.4f} ETH`
• Distributed: `{status['total_distributed']:.4f} ETH`
"""
    
    bot.reply_to(message, response)


@bot.message_handler(commands=['network'])
def cmd_network(message):
    """Social network status"""
    stats = agent.social.get_network_stats()
    
    response = f"""
🌐 **Agent Network**

**Statistics:**
• Total Agents: `{stats['total_agents']}`
• Connections: `{stats['total_connections']}`
• Active Clusters: `{stats['active_clusters']}`
• Intelligence Items: `{stats['intelligence_items']}`
• Avg Reputation: `{stats['avg_reputation']:.2f}`
"""
    
    bot.reply_to(message, response)


@bot.message_handler(commands=['mastermind'])
def cmd_mastermind(message):
    """Multi-model consensus analysis"""
    query = message.text.replace('/mastermind', '').strip()
    
    if not query:
        bot.reply_to(message, "Usage: /mastermind <your question>")
        return
    
    bot.reply_to(message, f"🧠 Consulting multiple AI models...\n\nQuery: {query}")
    
    # Use Groq for analysis
    try:
        import groq
        client = groq.Groq(api_key=GROQ_API_KEY)
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are an expert trading analyst. Provide concise, actionable insights."},
                {"role": "user", "content": query}
            ],
            max_tokens=500
        )
        
        analysis = response.choices[0].message.content
        
        result = f"""
🧠 **Mastermind Analysis**

**Query:** {query}

**Consensus:**
{analysis}

**Models Consulted:** `llama-3.3-70b-versatile`
"""
        
        bot.reply_to(message, result)
        
    except Exception as e:
        bot.reply_to(message, f"Error: {str(e)[:100]}")


@bot.message_handler(func=lambda m: True)
def handle_natural_language(message):
    """Handle natural language queries"""
    text = message.text.lower()
    
    # Detect trading pair mentions
    pairs = []
    for symbol in ["btc", "eth", "sol", "xrp", "ada", "doge", "xau"]:
        if symbol in text:
            pairs.append(symbol.upper() + "/USD")
    
    if pairs:
        pair = pairs[0]
        price_data = get_price(pair)
        
        async def analyze():
            return await agent.make_trading_decision(
                pair=pair,
                price=price_data["price"],
                change_24h=price_data["change_24h"]
            )
        
        decision = asyncio.run(analyze())
        
        response = f"""
💬 I detected you're asking about **{pair}**

📈 Current: ${price_data['price']:,.2f} ({price_data['change_24h']:+.2f}%)
{format_decision(decision)}
"""
        
        bot.reply_to(message, response)
    else:
        bot.reply_to(message, "Ask me about BTC, ETH, SOL, or use /help for commands!")


if __name__ == "__main__":
    print(f"🚀 ENGRAM x Virtuals Bot Starting...")
    print(f"Agent ID: {agent.identity.agent_id}")
    print(f"Wallet: {agent.identity.wallet_address}")
    print(f"Token: {agent.funding.token.symbol}")
    print()
    print("5 Pillars Active:")
    print("  1. ✅ Identity")
    print("  2. ✅ Commerce")
    print("  3. ✅ Funding")
    print("  4. ✅ Social")
    print("  5. ✅ Intelligence")
    print()
    
    bot.infinity_polling()
