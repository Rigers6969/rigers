# ForexAIBot for MetaTrader 5

The same bot as `forex_bot/` (trend rules + self-training AI filter + risk
limits), rewritten as an MT5 Expert Advisor. It runs inside MetaTrader 5 on
whatever account you're logged into, so no API keys are needed.

## Install

1. Put `ForexAIBot.mq5` in MT5's Experts folder. In MT5 choose
   **File > Open Data Folder**, then open `MQL5\Experts` and copy the file in.
2. Press **F4** to open MetaEditor. In its Navigator, under **Experts**,
   double-click `ForexAIBot.mq5` and press **F7** (Compile). The bottom panel
   should say `0 errors`.
3. Back in MT5, right-click **Expert Advisors** in the Navigator (Ctrl+N)
   and choose **Refresh**. `ForexAIBot` appears in the list.

## Backtest (do this first)

1. **View > Strategy Tester** (Ctrl+R).
2. Expert: `ForexAIBot`, Symbol: `EURUSD`, Timeframe: `H1`, a date range of
   2-3 years, Modelling: **1 minute OHLC**, Deposit: 10000.
3. Press **Start**, then look at the **Backtest** tab:
   - **Profit Factor** above 1.3 is good; below 1.0 means it lost money
   - **Maximal drawdown** under 20%
   - **Total trades** 100+ for the result to mean anything

## Run on a demo account

1. Log in to a **demo** account (File > Open an Account > demo).
2. Open an **EURUSD H1** chart and drag `ForexAIBot` onto it.
3. In the window that opens, tick **Allow Algo Trading** and click OK.
4. Turn on the **Algo Trading** button in the toolbar (it turns green).

The top-left of the chart shows what the bot is doing. Every trade gets a
stop-loss and take-profit straight away.

**Emergency stop:** click the **Algo Trading** button so it turns red, or
remove the EA from the chart. Close open trades from the Trade tab.

Real-money accounts are refused unless you set
**Allow trading on a REAL-money account** to `true` in the inputs. Don't do
that until the demo has worked for 1-2+ months.

## Settings (EA inputs)

| Input | Default | Meaning |
|---|---|---|
| Risk per trade | 1.0 | % of equity lost if the stop is hit |
| Max daily loss | 3.0 | stop opening trades for the day after losing this % |
| Use the AI filter | true | skip trades the AI rates below the threshold |
| AI threshold | 0.40 | minimum win chance (winners pay 2x losers, so ~0.34 is break-even) |
| Stop-loss / Take-profit | 1.5 / 3.0 ATR | distance in average-candle sizes |

Differences from the Python version: MT5's ATR uses a simple average, and the
AI trains on the chart's history inside MT5 rather than in Python. Results
will be similar but not identical.
