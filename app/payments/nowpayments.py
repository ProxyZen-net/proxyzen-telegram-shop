"""NOWPayments: оплата криптовалютой напрямую на адрес (USDT, BTC, ETH, LTC, TON…). Без IPN.

Клиент выбирает монету в боте, бот создаёт платёж (POST /v1/payment) и показывает адрес и сумму.
Статус бот опрашивает сам (GET /v1/payment/{id}) — для этого хватает одного API-ключа.
Ключ: account.nowpayments.io → Settings → Payments → API keys. Кошелёк для выплат должен быть указан в кабинете.
"""
from __future__ import annotations

import logging
from decimal import Decimal

import httpx

from .base import Field, Invoice, PaymentError, PaymentProvider

log = logging.getLogger("nowpayments")

TRANSPORT: httpx.AsyncBaseTransport | None = None   # подменяется в тестах

DEFAULT_COINS = ["usdttrc20", "usdtbsc", "usdtton", "usdtsol", "usdterc20", "usdtmatic", "usdcbsc", "usdcsol",
                 "btc", "eth", "xmr", "ltc", "ton", "trx", "sol", "bnbbsc", "doge", "xrp", "bch", "dash"]

LABELS = {
    "usdttrc20": "USDT (TRC20)", "usdtbsc": "USDT (BEP20)", "usdterc20": "USDT (ERC20)", "usdtton": "USDT (TON)",
    "usdtsol": "USDT (Solana)", "usdtmatic": "USDT (Polygon)", "usdcbsc": "USDC (BEP20)", "usdcsol": "USDC (Solana)",
    "usdc": "USDC (ERC20)", "usdcmatic": "USDC (Polygon)", "btc": "Bitcoin (BTC)", "eth": "Ethereum (ETH)",
    "ltc": "Litecoin (LTC)", "ton": "Toncoin (TON)", "trx": "TRON (TRX)", "sol": "Solana (SOL)", "bnbbsc": "BNB (BEP20)",
    "xmr": "Monero (XMR)", "doge": "Dogecoin (DOGE)", "xrp": "XRP", "bch": "Bitcoin Cash (BCH)", "dash": "Dash",
}

PAID = {"finished"}       # только окончательный статус: «confirmed» и «sending» бывают и при недоплате
DEAD = {"failed", "expired", "refunded"}


class NowPayments(PaymentProvider):
    code = "nowpayments"
    title = "Crypto"
    ttl = 86400                                     # сколько часов ждём перевод на адрес
    fields = [
        Field("api_key", "API key (account.nowpayments.io → Settings → Payments → API keys)"),
        Field("coins", "Монеты через запятую, коды NOWPayments (пусто или «-» — 20 популярных: USDT, USDC, BTC, ETH, XMR, LTC, TON…)", secret=False),
        Field("sandbox", "Sandbox", secret=False, toggle=True),
    ]

    def configured(self) -> bool:
        return bool(self.s.get("api_key"))

    def coins(self) -> list[str]:
        raw = (self.s.get("coins") or "").strip()
        if raw in ("", "-"):
            return DEFAULT_COINS
        return [c.strip().lower() for c in raw.replace(";", ",").replace(" ", ",").split(",") if c.strip()]

    async def options(self) -> list[tuple[str, str]]:
        return [(c, LABELS.get(c, c.upper())) for c in self.coins()]

    async def _call(self, method: str, path: str, json: dict | None = None):
        base = "https://api-sandbox.nowpayments.io/v1" if self.s.get("sandbox") == "1" else "https://api.nowpayments.io/v1"
        async with httpx.AsyncClient(base_url=base, timeout=25, transport=TRANSPORT, headers={"x-api-key": self.s.get("api_key", "")}) as http:
            try:
                r = await http.request(method, path, json=json)
                data = r.json()
            except (httpx.HTTPError, ValueError) as e:
                raise PaymentError(f"NOWPayments {path}: {e.__class__.__name__}") from e
        if r.status_code >= 400 or (isinstance(data, dict) and data.get("status") is False):
            msg = data.get("message") or data.get("code") if isinstance(data, dict) else data
            raise PaymentError(f"NOWPayments: {msg or 'HTTP ' + str(r.status_code)}")
        return data

    async def check_credentials(self) -> str:
        data = await self._call("GET", "/merchant/coins")
        enabled = {str(c).lower() for c in (data.get("selectedCurrencies") or [])}
        missing = [c for c in self.coins() if enabled and c not in enabled]
        if missing:
            raise PaymentError("в кабинете NOWPayments не включены монеты: " + ", ".join(missing)
                               + ". Включите их (Settings → Coins settings) или укажите другие монеты")
        return f"{len(self.coins())} монет: " + ", ".join(LABELS.get(c, c.upper()) for c in self.coins())

    async def create(self, amount_cents: int, payload: str, description: str, return_url: str, option: str | None = None) -> Invoice:
        coin = (option or self.coins()[0]).lower()
        if coin not in self.coins():
            raise PaymentError(f"NOWPayments: монета {coin} не включена")
        p = await self._call("POST", "/payment", {
            "price_amount": float(f"{amount_cents / 100:.2f}"), "price_currency": "usd", "pay_currency": coin,
            "order_id": payload, "order_description": description[:200],
        })
        if not p.get("payment_id") or not p.get("pay_address"):
            raise PaymentError("NOWPayments: пустой ответ при создании платежа")
        return Invoice(str(p["payment_id"]), "", address=str(p["pay_address"]), pay_amount=str(p.get("pay_amount")),
                       pay_currency=LABELS.get(coin, str(p.get("pay_currency", coin)).upper()), memo=str(p.get("payin_extra_id") or ""))

    @staticmethod
    def _partial_cents(p: dict) -> int:
        """Недоплата: сколько центов пришло на самом деле (доля от цены счёта, округление вниз)."""
        try:
            need, got, price = (Decimal(str(p.get(k) or 0)) for k in ("pay_amount", "actually_paid", "price_amount"))
            return max(0, int(price * 100 * min(got / need, Decimal(1)))) if need > 0 else 0
        except ArithmeticError:
            return 0

    async def statuses(self, ids: list[str]) -> dict[str, str]:
        out = {}
        for i in ids:
            try:
                p = await self._call("GET", f"/payment/{i}")
            except PaymentError as e:
                log.warning("payment %s: %s", i, e)
                continue
            st = str(p.get("payment_status", "")).lower()
            if st == "partially_paid":
                log.warning("payment %s partially paid: %s of %s %s", i, p.get("actually_paid"), p.get("pay_amount"), p.get("pay_currency"))
                out[i] = f"partial:{self._partial_cents(p)}"
                continue
            out[i] = "paid" if st in PAID else ("expired" if st in DEAD else "active")
        return out
