//+------------------------------------------------------------------+
//|                                                   ForexAIBot.mq5 |
//| Trend-following rules + a self-training AI filter + strict risk  |
//| limits. Same logic as the Python forex_bot, running inside MT5.  |
//|                                                                  |
//| Rule: BUY when EMA(12) crosses above EMA(26), price is above     |
//| EMA(200) and RSI is 40-70. SELL is the mirror image. Decided on  |
//| a closed candle, entered at the next one.                        |
//|                                                                  |
//| AI filter: on every signal the EA replays all earlier signals in |
//| the chart history, sees which ones won, trains a logistic        |
//| regression on them (only trades that had already finished) and   |
//| skips the new trade if its win chance is below the threshold.    |
//|                                                                  |
//| Test on a DEMO account first. Real accounts are refused unless   |
//| "Allow trading on a REAL-money account" is switched on.          |
//+------------------------------------------------------------------+
#property copyright   "Rigers"
#property version     "1.00"
#property description "Trend-following rules + self-training AI filter + strict risk limits."
#property description "Use a DEMO account first. Real-money accounts are blocked by default."

#include <Trade\Trade.mqh>

#define NF 12   // number of AI features

input group "Risk"
input double InpRiskPercent      = 1.0;    // Risk per trade (% of equity lost if the stop is hit)
input double InpMaxDailyLossPct  = 3.0;    // Stop opening trades for the day after losing this %
input bool   InpAllowRealAccount = false;  // Allow trading on a REAL-money account

input group "Strategy"
input int    InpFastEMA     = 12;    // Fast EMA
input int    InpSlowEMA     = 26;    // Slow EMA
input int    InpTrendEMA    = 200;   // Trend EMA (only buy above / sell below it)
input int    InpRSIPeriod   = 14;    // RSI period
input double InpRSILongMin  = 40.0;  // Buy only if RSI >= this
input double InpRSILongMax  = 70.0;  // ...and RSI <= this
input double InpRSIShortMin = 30.0;  // Sell only if RSI >= this
input double InpRSIShortMax = 60.0;  // ...and RSI <= this
input int    InpATRPeriod   = 14;    // ATR period (average candle size)
input double InpSLATR       = 1.5;   // Stop-loss = this many ATRs
input double InpTPATR       = 3.0;   // Take-profit = this many ATRs
input int    InpMaxHoldBars = 48;    // Close a trade after this many candles

input group "AI filter"
input bool   InpUseAI         = true;  // Use the AI filter
input double InpAIThreshold   = 0.40;  // Only trade if AI win chance >= this (0.40 = 40%)
input int    InpAIMinTrain    = 30;    // Finished past trades needed before the AI is used
input int    InpAIHistoryBars = 5000;  // Candles of history the AI learns from

input group "Other"
input ulong  InpMagic = 20261129;      // Magic number (tags this EA's trades)

CTrade   trade;
int      hFast = INVALID_HANDLE, hSlow = INVALID_HANDLE, hTrend = INVALID_HANDLE;
int      hRSI = INVALID_HANDLE, hATR = INVALID_HANDLE;
datetime g_lastBar = 0;
int      g_day = -1;
double   g_dayStartEquity = 0;
string   g_status = "Starting...";
string   g_lastAI = "n/a";

// History window, oldest first. Index g_n-1 = the last closed candle.
MqlRates g_r[];
double   g_fast[], g_slow[], g_trend[], g_rsi[], g_atr[];
int      g_n = 0;

//+------------------------------------------------------------------+
int OnInit()
  {
   if(InpRiskPercent <= 0 || InpRiskPercent > 5)
     { Alert("ForexAIBot: risk per trade must be between 0 and 5%"); return INIT_PARAMETERS_INCORRECT; }
   if(InpSLATR <= 0 || InpTPATR <= 0 || InpFastEMA >= InpSlowEMA)
     { Alert("ForexAIBot: check the strategy inputs"); return INIT_PARAMETERS_INCORRECT; }

   bool tester = (bool)MQLInfoInteger(MQL_TESTER);
   if(!tester && AccountInfoInteger(ACCOUNT_TRADE_MODE) == ACCOUNT_TRADE_MODE_REAL && !InpAllowRealAccount)
     {
      Alert("ForexAIBot: this is a REAL-money account. Practise on a demo account first. ",
            "If you really mean it, turn on 'Allow trading on a REAL-money account' in the inputs.");
      return INIT_PARAMETERS_INCORRECT;
     }

   hFast  = iMA(_Symbol, _Period, InpFastEMA, 0, MODE_EMA, PRICE_CLOSE);
   hSlow  = iMA(_Symbol, _Period, InpSlowEMA, 0, MODE_EMA, PRICE_CLOSE);
   hTrend = iMA(_Symbol, _Period, InpTrendEMA, 0, MODE_EMA, PRICE_CLOSE);
   hRSI   = iRSI(_Symbol, _Period, InpRSIPeriod, PRICE_CLOSE);
   hATR   = iATR(_Symbol, _Period, InpATRPeriod);
   if(hFast == INVALID_HANDLE || hSlow == INVALID_HANDLE || hTrend == INVALID_HANDLE ||
      hRSI == INVALID_HANDLE || hATR == INVALID_HANDLE)
     { Alert("ForexAIBot: could not create indicators"); return INIT_FAILED; }

   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(20);
   trade.SetTypeFillingBySymbol(_Symbol);
   UpdateDay();
   ShowStatus();
   return INIT_SUCCEEDED;
  }

//+------------------------------------------------------------------+
void OnDeinit(const int reason)
  {
   IndicatorRelease(hFast);
   IndicatorRelease(hSlow);
   IndicatorRelease(hTrend);
   IndicatorRelease(hRSI);
   IndicatorRelease(hATR);
   Comment("");
  }

//+------------------------------------------------------------------+
void OnTick()
  {
   datetime bar = iTime(_Symbol, _Period, 0);
   if(bar == 0 || bar == g_lastBar)
      return;
   // Only mark the candle as handled once the data was ready.
   if(OnNewBar())
      g_lastBar = bar;
   ShowStatus();
  }

//+------------------------------------------------------------------+
bool OnNewBar()
  {
   UpdateDay();
   CloseStaleTrades();

   int avail = Bars(_Symbol, _Period) - 1;
   int want = InpUseAI ? InpAIHistoryBars : 400;
   int n = MathMin(want, avail);
   if(n < InpTrendEMA + 120)
     { g_status = "Waiting for more chart history"; return true; }
   if(!LoadHistory(n))
     { g_status = "Loading indicator data..."; return false; }

   int L = g_n - 1;
   int dir = SignalAt(L);
   if(dir == 0)
     { g_status = TimeToString(g_r[L].time) + "  no signal"; return true; }
   string side = (dir == 1) ? "BUY" : "SELL";

   if(HasOpenPosition())
     { g_status = side + " signal skipped - already in a trade"; return true; }
   if(DailyLimitHit())
     { g_status = side + " signal skipped - daily loss limit reached"; return true; }

   double prob = -1;
   if(InpUseAI)
     {
      prob = AIProbability(L, dir);
      g_lastAI = (prob < 0) ? "still learning" : DoubleToString(prob * 100, 0) + "%";
      if(prob >= 0 && prob < InpAIThreshold)
        {
         g_status = side + " signal vetoed by AI (win chance " + g_lastAI + ")";
         Print("ForexAIBot: ", g_status);
         return true;
        }
     }

   OpenTrade(dir, side);
   return true;
  }

//+------------------------------------------------------------------+
bool LoadHistory(int n)
  {
   if(BarsCalculated(hFast) < n + 1 || BarsCalculated(hSlow) < n + 1 || BarsCalculated(hTrend) < n + 1 ||
      BarsCalculated(hRSI) < n + 1 || BarsCalculated(hATR) < n + 1)
      return false;
   ArraySetAsSeries(g_r, false);
   if(CopyRates(_Symbol, _Period, 1, n, g_r) != n) return false;
   if(CopyBuffer(hFast, 0, 1, n, g_fast) != n) return false;
   if(CopyBuffer(hSlow, 0, 1, n, g_slow) != n) return false;
   if(CopyBuffer(hTrend, 0, 1, n, g_trend) != n) return false;
   if(CopyBuffer(hRSI, 0, 1, n, g_rsi) != n) return false;
   if(CopyBuffer(hATR, 0, 1, n, g_atr) != n) return false;
   g_n = n;
   return true;
  }

//+------------------------------------------------------------------+
//| +1 buy, -1 sell, 0 nothing, at window index i                    |
//+------------------------------------------------------------------+
int SignalAt(int i)
  {
   if(i < 1)
      return 0;
   bool crossUp   = g_fast[i] > g_slow[i] && g_fast[i - 1] <= g_slow[i - 1];
   bool crossDown = g_fast[i] < g_slow[i] && g_fast[i - 1] >= g_slow[i - 1];
   double c = g_r[i].close;
   if(crossUp && c > g_trend[i] && g_rsi[i] >= InpRSILongMin && g_rsi[i] <= InpRSILongMax)
      return 1;
   if(crossDown && c < g_trend[i] && g_rsi[i] >= InpRSIShortMin && g_rsi[i] <= InpRSIShortMax)
      return -1;
   return 0;
  }

//+------------------------------------------------------------------+
//| Market snapshot at candle i, flipped for sells. Needs i >= 100.  |
//+------------------------------------------------------------------+
bool Features(int i, int dir, double &x[])
  {
   double a = g_atr[i];
   if(a <= 0 || i < 100)
      return false;
   double c = g_r[i].close;
   int lags[4] = {1, 4, 12, 24};
   for(int k = 0; k < 4; k++)
      x[k] = (c - g_r[i - lags[k]].close) / a * dir;
   x[4] = (c - g_fast[i]) / a * dir;
   x[5] = (c - g_slow[i]) / a * dir;
   x[6] = (c - g_trend[i]) / a * dir;
   x[7] = (g_rsi[i] - 50.0) / 50.0 * dir;
   double sum = 0;
   for(int j = 0; j < 100; j++)
      sum += g_atr[i - j];
   x[8] = (sum > 0) ? a / (sum / 100.0) : 1.0;
   MqlDateTime dt;
   TimeToStruct(g_r[i].time, dt);
   double ang = 2.0 * 3.14159265358979 * dt.hour / 24.0;
   x[9]  = MathSin(ang);
   x[10] = MathCos(ang);
   x[11] = dir;
   return true;
  }

//+------------------------------------------------------------------+
//| Replay a trade signalled at candle sig (entered next open).       |
//| Returns false if it was still open at candle lastIdx.             |
//| rmult = result in units of the amount risked (+2 = won 2x risk).  |
//| If one candle touches stop and target, the stop counts (pessimistic).
//+------------------------------------------------------------------+
bool Simulate(int sig, int dir, int lastIdx, double &rmult)
  {
   int e = sig + 1;
   if(e > lastIdx)
      return false;
   double half = g_r[e].spread * _Point / 2.0;
   if(half <= 0)
      half = SymbolInfoInteger(_Symbol, SYMBOL_SPREAD) * _Point / 2.0;
   double risk = InpSLATR * g_atr[sig];
   if(risk <= 0)
      return false;
   double entry = g_r[e].open + dir * half;
   double sl = entry - dir * risk;
   double tp = entry + dir * InpTPATR * g_atr[sig];
   int last = MathMin(sig + InpMaxHoldBars, lastIdx);
   double exitPrice = 0;
   bool done = false;

   for(int j = e; j <= last && !done; j++)
     {
      if(dir == 1)
        {
         double o = g_r[j].open - half, lo = g_r[j].low - half, hi = g_r[j].high - half;
         if(j > e && o <= sl)  { exitPrice = o;  done = true; }
         else if(lo <= sl)     { exitPrice = sl; done = true; }
         else if(hi >= tp)     { exitPrice = tp; done = true; }
        }
      else
        {
         double o = g_r[j].open + half, lo = g_r[j].low + half, hi = g_r[j].high + half;
         if(j > e && o >= sl)  { exitPrice = o;  done = true; }
         else if(hi >= sl)     { exitPrice = sl; done = true; }
         else if(lo <= tp)     { exitPrice = tp; done = true; }
        }
     }
   if(!done)
     {
      if(sig + InpMaxHoldBars > lastIdx)
         return false;  // still running at lastIdx - outcome unknown, don't learn from it
      exitPrice = g_r[last].close - dir * half;  // timed out
     }
   rmult = dir * (exitPrice - entry) / risk;
   return true;
  }

//+------------------------------------------------------------------+
//| Train on all earlier finished signals, score the one at L.       |
//| Returns -1 when there isn't enough data to trust the model yet.  |
//+------------------------------------------------------------------+
double AIProbability(int L, int dir)
  {
   double X[], y[], x[NF];
   int m = 0, wins = 0;
   ArrayResize(X, 0, 4096);
   ArrayResize(y, 0, 512);
   for(int i = 100; i < L; i++)
     {
      int d = SignalAt(i);
      if(d == 0)
         continue;
      double rm = 0;
      if(!Simulate(i, d, L, rm))
         continue;
      if(!Features(i, d, x))
         continue;
      ArrayResize(X, (m + 1) * NF, 4096);
      ArrayResize(y, m + 1, 512);
      for(int k = 0; k < NF; k++)
         X[m * NF + k] = x[k];
      y[m] = (rm > 0) ? 1.0 : 0.0;
      wins += (int)y[m];
      m++;
     }
   if(m < InpAIMinTrain || wins == 0 || wins == m)
      return -1;

   // Standardise each feature.
   double mu[NF], sd[NF];
   for(int k = 0; k < NF; k++)
     {
      double s = 0, s2 = 0;
      for(int i = 0; i < m; i++)
        { s += X[i * NF + k]; s2 += X[i * NF + k] * X[i * NF + k]; }
      mu[k] = s / m;
      double var = s2 / m - mu[k] * mu[k];
      sd[k] = (var > 1e-12) ? MathSqrt(var) : 1.0;
     }
   for(int i = 0; i < m; i++)
      for(int k = 0; k < NF; k++)
         X[i * NF + k] = (X[i * NF + k] - mu[k]) / sd[k];

   // L2-regularised logistic regression by gradient descent (like sklearn C=0.3).
   double w[NF], gw[NF];
   ArrayInitialize(w, 0.0);
   double b = 0, lambda = 1.0 / (0.3 * m), lr = 0.1;
   for(int it = 0; it < 800; it++)
     {
      ArrayInitialize(gw, 0.0);
      double gb = 0;
      for(int i = 0; i < m; i++)
        {
         double z = b;
         for(int k = 0; k < NF; k++)
            z += w[k] * X[i * NF + k];
         double err = 1.0 / (1.0 + MathExp(-z)) - y[i];
         for(int k = 0; k < NF; k++)
            gw[k] += err * X[i * NF + k];
         gb += err;
        }
      for(int k = 0; k < NF; k++)
         w[k] -= lr * (gw[k] / m + lambda * w[k]);
      b -= lr * gb / m;
     }

   if(!Features(L, dir, x))
      return -1;
   double z = b;
   for(int k = 0; k < NF; k++)
      z += w[k] * (x[k] - mu[k]) / sd[k];
   return 1.0 / (1.0 + MathExp(-z));
  }

//+------------------------------------------------------------------+
//| Lots so that hitting the stop loses ~InpRiskPercent of equity.   |
//+------------------------------------------------------------------+
double CalcLots(double slDist, ENUM_ORDER_TYPE type, double price)
  {
   double equity    = AccountInfoDouble(ACCOUNT_EQUITY);
   double tickSize  = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_SIZE);
   double tickValue = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_VALUE);
   double step      = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   double minLot    = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double maxLot    = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX);
   if(equity <= 0 || tickSize <= 0 || tickValue <= 0 || step <= 0 || slDist <= 0)
      return 0;

   double lossPerLot = slDist / tickSize * tickValue;
   double lots = MathFloor(equity * InpRiskPercent / 100.0 / lossPerLot / step) * step;
   lots = MathMin(lots, maxLot);

   double margin = 0, freeMargin = AccountInfoDouble(ACCOUNT_MARGIN_FREE);
   if(lots >= minLot && OrderCalcMargin(type, _Symbol, lots, price, margin) && margin > freeMargin * 0.9)
      lots = MathFloor(lots * freeMargin * 0.9 / margin / step) * step;

   // Never round UP to the minimum lot: that would risk more than asked.
   if(lots < minLot)
      return 0;
   int digits = (int)MathMax(0, MathCeil(-MathLog10(step) - 1e-9));
   return NormalizeDouble(lots, digits);
  }

//+------------------------------------------------------------------+
void OpenTrade(int dir, string side)
  {
   if(!TerminalInfoInteger(TERMINAL_TRADE_ALLOWED) || !MQLInfoInteger(MQL_TRADE_ALLOWED))
     { g_status = side + " signal - but Algo Trading is OFF (turn on the Algo Trading button)"; return; }

   int L = g_n - 1;
   double slDist = InpSLATR * g_atr[L];
   double tpDist = InpTPATR * g_atr[L];
   double minDist = (SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL) +
                     SymbolInfoInteger(_Symbol, SYMBOL_SPREAD)) * _Point;
   if(slDist <= minDist)
     { g_status = side + " signal skipped - stop would be too close for this broker"; return; }

   MqlTick tick;
   if(!SymbolInfoTick(_Symbol, tick))
     { g_status = "no price available"; return; }
   ENUM_ORDER_TYPE type = (dir == 1) ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
   double price = (dir == 1) ? tick.ask : tick.bid;
   double lots = CalcLots(slDist, type, price);
   if(lots <= 0)
     { g_status = side + " signal skipped - account too small for the minimum lot at this risk"; return; }

   double sl = NormalizeDouble(price - dir * slDist, _Digits);
   double tp = NormalizeDouble(price + dir * tpDist, _Digits);
   bool ok = (dir == 1) ? trade.Buy(lots, _Symbol, price, sl, tp, "ForexAIBot")
                        : trade.Sell(lots, _Symbol, price, sl, tp, "ForexAIBot");
   uint rc = trade.ResultRetcode();
   if(ok && (rc == TRADE_RETCODE_DONE || rc == TRADE_RETCODE_PLACED))
      g_status = StringFormat("%s %.2f lots at %s, SL %s, TP %s, AI %s", side, lots,
                              DoubleToString(price, _Digits), DoubleToString(sl, _Digits),
                              DoubleToString(tp, _Digits), g_lastAI);
   else
      g_status = StringFormat("%s order FAILED: %u %s", side, rc, trade.ResultRetcodeDescription());
   Print("ForexAIBot: ", g_status);
  }

//+------------------------------------------------------------------+
bool HasOpenPosition()
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong ticket = PositionGetTicket(i);
      if(ticket > 0 && PositionGetString(POSITION_SYMBOL) == _Symbol &&
         (ulong)PositionGetInteger(POSITION_MAGIC) == InpMagic)
         return true;
     }
   return false;
  }

//+------------------------------------------------------------------+
void CloseStaleTrades()
  {
   long maxAge = (long)InpMaxHoldBars * PeriodSeconds(_Period);
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong ticket = PositionGetTicket(i);
      if(ticket == 0 || PositionGetString(POSITION_SYMBOL) != _Symbol ||
         (ulong)PositionGetInteger(POSITION_MAGIC) != InpMagic)
         continue;
      if((long)(TimeCurrent() - (datetime)PositionGetInteger(POSITION_TIME)) >= maxAge)
        {
         if(trade.PositionClose(ticket))
            Print("ForexAIBot: closed trade ", ticket, " after ", InpMaxHoldBars, " candles");
        }
     }
  }

//+------------------------------------------------------------------+
void UpdateDay()
  {
   MqlDateTime dt;
   TimeToStruct(TimeCurrent(), dt);
   if(dt.day_of_year != g_day)
     {
      g_day = dt.day_of_year;
      g_dayStartEquity = AccountInfoDouble(ACCOUNT_EQUITY);
     }
  }

//+------------------------------------------------------------------+
bool DailyLimitHit()
  {
   if(g_dayStartEquity <= 0)
      return true;
   double eq = AccountInfoDouble(ACCOUNT_EQUITY);
   return (g_dayStartEquity - eq) / g_dayStartEquity * 100.0 >= InpMaxDailyLossPct;
  }

//+------------------------------------------------------------------+
void ShowStatus()
  {
   string acct = "DEMO";
   long mode = AccountInfoInteger(ACCOUNT_TRADE_MODE);
   if(mode == ACCOUNT_TRADE_MODE_REAL)    acct = "REAL MONEY";
   if(mode == ACCOUNT_TRADE_MODE_CONTEST) acct = "CONTEST";
   double eq = AccountInfoDouble(ACCOUNT_EQUITY);
   double dayPct = (g_dayStartEquity > 0) ? (eq - g_dayStartEquity) / g_dayStartEquity * 100.0 : 0;
   Comment(StringFormat("ForexAIBot  |  %s %s  |  %s account\n"
                        "Today: %+.2f%%  (stops at -%.1f%%)   Risk/trade: %.1f%%\n"
                        "AI filter: %s   last AI win chance: %s\n"
                        "Last: %s",
                        _Symbol, EnumToString(_Period), acct,
                        dayPct, InpMaxDailyLossPct, InpRiskPercent,
                        InpUseAI ? "ON" : "OFF", g_lastAI, g_status));
  }
//+------------------------------------------------------------------+
