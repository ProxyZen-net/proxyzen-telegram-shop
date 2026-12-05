"""Enot.io: оплата российскими картами и через СБП (только для плательщиков из России).
Документация: https://docs.enot.io/e/new/create-invoice, https://docs.enot.io/e/new/invoice-info-new
Ключи: кабинет Enot → Кассы → Интеграция (ID кассы и секретный ключ).
Вебхук не нужен — бот сам проверяет статус счёта. Счёт выставляется в рублях по курсу ЦБ РФ
(или в долларах, если включить «Счёт в USD»)."""
from __future__ import annotations

import secrets
import time
from decimal import ROUND_UP, Decimal, InvalidOperation

import httpx

from .base import Field, Invoice, PaymentError, PaymentProvider

TRANSPORT: httpx.AsyncBaseTransport | None = None   # подменяется в тестах
RATE_URL = "https://www.cbr-xml-daily.ru/daily_json.js"
_rate_cache: tuple[float, Decimal] | None = None     # (когда получен, рублей за $1)

LABELS = {"ru": "💳 Карта РФ / СБП", "en": "💳 Russian card / SBP"}


class Enot(PaymentProvider):
    code = "enot"
    title = "Enot (карты РФ, СБП / RU cards, SBP)"
    fields = [
        Field("shop_id", "ID кассы / Shop ID (Enot → Кассы → Интеграция)", secret=False),
        Field("secret_key", "Секретный ключ / Secret key"),
        Field("fee", "Наценка, % / Fee markup, % (необязательно / optional, 0–30)", secret=False),
        Field("usd", "Счёт в USD / Invoice in USD", secret=False, toggle=True),
    ]
    ttl = 3 * 3600

    def label(self, lang: str) -> str:
        return LABELS["ru" if lang in _ru_langs() else "en"]

    def _fee(self) -> Decimal:
        raw = str(self.s.get("fee") or "0").strip().replace(",", ".").rstrip("%") or "0"
        try:
            fee = Decimal(raw)
        except InvalidOperation as e:
            raise PaymentError("Enot: наценка — число от 0 до 30 / fee must be a number 0–30") from e
        if not Decimal(0) <= fee <= Decimal(30):
            raise PaymentError("Enot: наценка — число от 0 до 30 / fee must be a number 0–30")
        return fee

    def configured(self) -> bool:
        return bool(self.s.get("shop_id") and self.s.get("secret_key"))

    async def _http(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(base_url="https://api.enot.io", timeout=20, transport=TRANSPORT,
                                 headers={"x-api-key": self.s.get("secret_key", ""), "Accept": "application/json"})

    @staticmethod
    def _data(r: httpx.Response, what: str) -> dict:
        try:
            body = r.json()
        except ValueError as e:
            raise PaymentError(f"Enot {what}: HTTP {r.status_code}") from e
        if r.status_code >= 400 or not body.get("status_check") or not isinstance(body.get("data"), dict):
            raise PaymentError(f"Enot {what}: {body.get('error') or 'HTTP ' + str(r.status_code)}")
        return body["data"]

    async def _rub_rate(self) -> Decimal:
        global _rate_cache
        if _rate_cache and time.time() - _rate_cache[0] < 3600:
            return _rate_cache[1]
        try:
            async with httpx.AsyncClient(timeout=15, transport=TRANSPORT) as http:
                rate = Decimal(str((await http.get(RATE_URL)).json()["Valute"]["USD"]["Value"]))
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as e:
            if _rate_cache:
                return _rate_cache[1]
            raise PaymentError(f"Enot: не удалось получить курс USD/RUB ({e.__class__.__name__})") from e
        _rate_cache = (time.time(), rate)
        return rate

    async def check_credentials(self) -> str:
        """Проверяем ключи запросом несуществующего счёта: 404 — ключи верные, 401 — нет."""
        self._fee()
        async with await self._http() as http:
            try:
                r = await http.get("/invoice/info", params={"shop_id": self.s.get("shop_id", ""), "order_id": "check-" + secrets.token_hex(4)})
            except httpx.HTTPError as e:
                raise PaymentError(f"Enot: {e.__class__.__name__}") from e
        if r.status_code in (401, 403):
            raise PaymentError("Enot: неверный ID кассы или секретный ключ")
        return "Enot"

    async def create(self, amount_cents: int, payload: str, description: str, return_url: str) -> Invoice:
        usd = Decimal(amount_cents) / 100
        fee = self._fee()
        if self.s.get("usd") == "1":
            currency, amount = "USD", usd
        else:
            currency, amount = "RUB", usd * await self._rub_rate()
        amount = (amount * (1 + fee / 100)).quantize(Decimal("0.01"), rounding=ROUND_UP)
        order_id = f"bot-{payload.replace(':', '-')}-{secrets.token_hex(3)}"   # не «pz-…»: такие номера у сайта ProxyZen
        async with await self._http() as http:
            try:
                r = await http.post("/invoice/create", json={
                    "amount": float(amount), "currency": currency, "order_id": order_id, "shop_id": self.s.get("shop_id", ""),
                    "expire": self.ttl // 60, "comment": description[:255], "success_url": return_url, "fail_url": return_url,
                })
            except httpx.HTTPError as e:
                raise PaymentError(f"Enot create: {e.__class__.__name__}") from e
        data = self._data(r, "create")
        if not data.get("url"):
            raise PaymentError("Enot create: нет ссылки на оплату")
        return Invoice(str(data["id"]), str(data["url"]))

    async def statuses(self, ids: list[str]) -> dict[str, str]:
        out = {}
        async with await self._http() as http:
            for i in ids:
                try:
                    r = await http.get("/invoice/info", params={"shop_id": self.s.get("shop_id", ""), "invoice_id": i})
                    st = self._data(r, "info").get("status")
                except (httpx.HTTPError, PaymentError):
                    continue    # не получилось — проверим в следующий раз
                out[i] = {"success": "paid", "fail": "expired", "expired": "expired"}.get(st, "active")
        return out


def _ru_langs() -> set[str]:
    from ..i18n import RU_LANGS
    return RU_LANGS
