# Forex AI bot - handoff for a new Claude chat

Paste everything below into a new chat.

---

Hi Claude. I'm continuing a project from another chat. Here is everything done so far:

**Me:** Beginner, no trading or coding experience. Windows PC (user folder C:\Users\GERSI). I have MetaTrader 5 installed. Explain things step by step, one small step at a time.

**The project:** An AI forex trading bot, in my GitHub repo **Rigers6969/rigers** (public), branch **claude/inspiring-babbage-3s671h**.

**What exists:**
1. **MT5 version (the one I'm using):** `mt5/ForexAIBot.mq5`, an MT5 Expert Advisor.
   - Strategy: BUY when EMA(12) crosses above EMA(26), price above EMA(200), RSI 40-70. SELL is the mirror (RSI 30-60). H1 timeframe, EURUSD.
   - AI filter: a logistic regression that trains on past signals from chart history (only ones already finished) and skips trades with win chance below 40%.
   - Risk: stop-loss 1.5x ATR, take-profit 3x ATR, 1% of equity risked per trade, max 3% daily loss, one trade at a time, closes after 48 candles. Refuses real-money accounts unless an input is switched on.
   - **Status:** installed in MT5 and compiled with **0 errors**. NOT yet backtested.
2. **Python version:** `forex_bot/` folder (same strategy, connects to OANDA with an API key). It ran on my PC at `C:\Users\GERSI\ai-trading-bot\rigers-claude-inspiring-babbage-3s671h` (`python -m forex_bot demo` worked). I switched to MT5 instead, so no OANDA account.

**Next step:** Run the MT5 Strategy Tester backtest of ForexAIBot on **EURUSD, H1, last 3 years, Modelling "1 minute OHLC", deposit 10000**, then read **Profit Factor** (want above 1.3), **Maximal drawdown** (want under 20%) and **Total trades** (want 100+). If it looks good, run it on an MT5 **demo** account for 1-2 months before any real money.

If you can control my computer (Computer use), please open MetaTrader 5 and run that backtest for me. Otherwise guide me one step at a time.
