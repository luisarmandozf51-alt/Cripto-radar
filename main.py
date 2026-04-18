import os
import time
import requests
from datetime import datetime

# ─── Configurações ───────────────────────────────────────────
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID        = os.environ.get("CHAT_ID")
ALERT_THRESHOLD = -20.0   # % de queda para alertar
CHECK_INTERVAL  = 3600    # verificar a cada 1 hora (segundos)

TOKENS = {
    # id CoinGecko   : nome exibido
    "bitcoin"        : "Bitcoin (BTC)",
    "ethereum"       : "Ethereum (ETH)",
    "solana"         : "Solana (SOL)",
    "ethena"         : "Ethena (ENA)",
    "canton-network" : "Canton (CANTON)",
    "render-token"   : "Render (RENDER)",
    "helium"         : "Helium (HNT)",
    "story-protocol" : "Story (IP)",
    "io-net"         : "Io.net (IO)",
}

# ─── Funções ─────────────────────────────────────────────────

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    requests.post(url, json={
        "chat_id": CHAT_ID,
        "text": msg,
        "parse_mode": "Markdown"
    })

def get_prices():
    ids = ",".join(TOKENS.keys())
    url = (
        "https://api.coingecko.com/api/v3/simple/price"
        f"?ids={ids}&vs_currencies=usd&include_24hr_change=true"
    )
    res = requests.get(url, timeout=15)
    res.raise_for_status()
    return res.json()

def check_alerts(data):
    alerts = []
    for token_id, name in TOKENS.items():
        info = data.get(token_id, {})
        change = info.get("usd_24h_change")
        price  = info.get("usd")
        if change is not None and change <= ALERT_THRESHOLD:
            alerts.append((name, price, change))
    return alerts

def fmt_price(p):
    if p >= 100: return f"${p:,.2f}"
    if p >= 1:   return f"${p:.3f}"
    return f"${p:.5f}"

def run():
    send_telegram("🤖 *Crypto Radar ativado!*\nMonitorando 9 tokens — alertas de queda ≥20% em 24h.")
    print("Bot iniciado.")

    while True:
        try:
            now = datetime.now().strftime("%d/%m %H:%M")
            print(f"[{now}] Verificando preços...")
            data   = get_prices()
            alerts = check_alerts(data)

            if alerts:
                for name, price, change in alerts:
                    msg = (
                        f"🚨 *ALERTA DE QUEDA — {name}*\n"
                        f"Preço: {fmt_price(price)}\n"
                        f"Variação 24h: `{change:.1f}%`\n"
                        f"_{now}_"
                    )
                    send_telegram(msg)
                    print(f"Alerta enviado: {name} {change:.1f}%")
            else:
                print("Nenhuma queda ≥20% detectada.")

        except Exception as e:
            print(f"Erro: {e}")
            send_telegram(f"⚠️ Erro no bot: {e}")

        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    run()
