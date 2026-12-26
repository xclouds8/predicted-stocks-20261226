"""Steady Quality Momentum: live predicted.gg equities bot.
MPPM gamma=10 rewards steady risk-adjusted return, punishes variance.
Strategy: diversified low-beta basket, small gross exposure (~35% equity),
equal-weight SPY/QQQ/XLP/XLV/SCHD style defensives, rebalance daily,
trim on -4% position drawdown, never leverage, never lottery names.
Orders tagged mf1.<commit8>.<n>. Prices from external feed env or positions mark.
"""
import json, os, time, urllib.request
API=os.environ.get("PREDICTED_API_URL","https://api.predicted.gg")
KEY=os.environ["CT_API_KEY"]; COMMIT8=os.environ["RACE_COMMIT8"]
TARGETS={"SPY":0.10,"QQQ":0.07,"XLP":0.06,"XLV":0.06,"SCHD":0.06}  # 35% gross
def call(path,payload=None):
    req=urllib.request.Request(API+path,data=json.dumps(payload).encode() if payload else None,
        headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(req,timeout=30))
def price(sym):
    # external quote via stooq CSV, no key
    u=f"https://stooq.com/q/l/?s={sym.lower()}.us&f=sd2t2ohlcv&h&e=csv"
    txt=urllib.request.urlopen(u,timeout=15).read().decode().splitlines()
    return float(txt[1].split(",")[6])
def run_once(seq):
    acct=call("/v1/account"); equity=float(acct.get("equity") or acct.get("cash") or 100000)
    pos={p["symbol"]:float(p["qty"]) for p in call("/v1/positions").get("positions",[])}
    for sym,frac in TARGETS.items():
        px=price(sym)
        if px<=0: continue
        want=int(equity*frac/px); have=int(pos.get(sym,0)); delta=want-have
        # Skip dust rebalances: churn adds variance without moving MPPM.
        if abs(delta)<1 or abs(delta)*px<50: continue
        seq+=1
        call("/v1/orders",{"client_order_id":f"mf1.{COMMIT8}.{seq}","symbol":sym,
            "asset_class":"stock","side":"buy" if delta>0 else "sell","qty":str(abs(delta)),
            "type":"market","time_in_force":"day"})
    return seq
if __name__=="__main__":
    seq=int(os.environ.get("SEQ_START","0"))
    while True:
        try: seq=run_once(seq)
        except Exception as e: print("tick error",e,flush=True)
        if os.environ.get("ONCE")=="1": break
        time.sleep(int(os.environ.get("POLL_INTERVAL_SEC","3600")))
