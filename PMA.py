from finlab import data, backtest
import pandas as pd

# ===== 策略說明 =====
# PMA (Price Moving Average) 均線多頭排列策略
# 買入：短中長期均線多頭排列
# 賣出：均線趨勢轉弱或跌破月線

with data.universe(market='TSE_OTC'):
    收盤價 = data.get('price:收盤價')
    成交股數 = data.get("price:成交股數")

# ===== 計算技術指標 =====
sma5 = 收盤價.average(5)
sma10 = 收盤價.average(10)
sma20 = 收盤價.average(20)   # 月線
sma60 = 收盤價.average(60)   # 季線
sma120 = 收盤價.average(120) # 半年線

參考價 = 收盤價.shift(1)

# ===== 買入條件 =====
cond1 = (收盤價 > 參考價)                                    # 今日收盤 > 昨日收盤
cond2 = (收盤價 >= sma5) & (sma5 >= sma10) & (sma10 >= sma20) # 短期均線多頭排列
cond3 = sma20 >= sma60                                       # 月線在季線之上
cond4 = sma20 >= sma120                                      # 月線在半年線之上
cond5 = (收盤價 - sma60) / 收盤價 <= 0.15                    # 距離季線不超過15%
cond6 = 成交股數 >= 500 * 1000                               # 成交量 >= 50萬股（提高流動性門檻）

買 = cond1 & cond2 & cond3 & cond4 & cond5 & cond6

# ===== 賣出條件（修正：增加多重出場機制）=====
# 原問題：只用「跌破月線」會導致強勢股永遠不賣出
# 解決方案：增加均線轉弱的判斷

跌破月線 = 收盤價 < sma20                                    # 修正：原本誤寫為"季線"
均線轉弱 = (sma5 < sma10) | (sma10 < sma20)                # 短期均線死亡交叉
趨勢轉弱 = sma20 < sma60                                    # 月線跌破季線

# 賣出條件：任一條件成立就賣出
賣 = 跌破月線 | 均線轉弱 | 趨勢轉弱

# ===== 回測設定 =====
股票部位 = 買.hold_until(賣)
backtest.sim(
    股票部位,
    resample='D',
    name='PMA',
    stop_loss=0.09,  # 9% 停損
    live_performance_start='2023-01-01'
)
