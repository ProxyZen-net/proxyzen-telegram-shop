<p align="center">
  <img src="https://proxyzen.net/images/icon-192.png" width="88" alt="ProxyZen">
</p>

<h1 align="center">ProxyZen Telegram Shop</h1>

<p align="center">
  A ready-made Telegram bot that sells proxies under <b>your own brand</b> — IPv4, IPv6, residential and mobile.<br>
  Powered by the <a href="https://proxyzen.net/en/api">ProxyZen API</a>. Python 3.9+, no Docker, installs in 5 minutes.
</p>

<p align="center">
  <a href="https://proxyzen.net"><img src="https://img.shields.io/badge/proxies-proxyzen.net-4F46E5" alt="proxyzen.net"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/aiogram-3-2CA5E0" alt="aiogram 3">
  <img src="https://img.shields.io/badge/version-2.2.2-success" alt="version">
</p>

**[English](#english) · [Русский](#русский)**

---

## English

### What's new in 2.2.2
- Important fix: NOWPayments crypto payments are credited by the amount actually received, after the final confirmation. If you accept NOWPayments, update the bot.

### What's new in 2.2.1
- Residential: all countries are listed. If a country has no IPs online right now, the bot says so. Such attempts use no traffic.
- Fills in the region where a country works only together with a region.

### What's new in 2.2.0
- Residential: new gateway. The bot takes the address and ports from the plan itself, so the bot no longer needs an update when the address changes.
- Each customer has one residential plan: one address, username and password.
- Fills in the city where a region works only together with a city.

### What's new in 2.1.1
- Fixed: the admin user card (Admin → Users) no longer fails to open after a user is found.
- If a user is not found, the bot explains that they must press /start first and waits for the next ID — no need to reopen the search.
- User search also accepts a t.me/username link.

### What's new in 2.1.0
- New payment method: Russian bank cards and SBP via [Enot](https://enot.io) (shop ID and secret key; no webhook needed).

### What's new in 2.0.3
- The whole menu is now inline buttons under the message instead of the bottom keyboard — visible right away on any phone.
- “‹ Back” and “🏠 Main menu” buttons in every section.
- Language switch button in the main menu (Russian ⇄ English).
- `/menu` command in Telegram's blue “Menu” button.
- Crypto payments via [NOWPayments](https://nowpayments.io): address, amount and QR code right in the bot (USDT, BTC, ETH, TON and more).
- Renewal reminder 48 hours ahead and an alert when residential/mobile traffic is running low.

### What your customers get
- 🌐 **IPv4 / IPv6** by country and period, delivered instantly in the chat and as a `.txt` file
- 🏠 **Residential** and 📱 **mobile** proxies per GB — country, city and carrier targeting, rotating or sticky IPs
- 📦 **My proxies** — credentials, one-tap renewal, auto-renew, reset password, connection-string builder
- 💰 **Top-ups** via [@CryptoBot](https://t.me/CryptoBot) or [NOWPayments](https://nowpayments.io) — address, amount and QR code right in the chat (USDT, TON, BTC…); add any other payment method with a small Python class
- 🧭 **Inline menu** — every button sits under the message, with “‹ Back” and “🏠 Main menu” in every section and a one-tap language switch
- 🎁 Referral bonus for inviting friends, English and Russian interface

### What you get as the owner (`/admin`)
- **Prices** — your cost, your price and your profit for every product; set your own price or a markup. Selling below cost is blocked.
- **Statistics** — revenue, cost and profit for today / 7 / 30 days, top countries, users
- **Broadcasts** with images and buttons, **user management** (balance, ban, message)
- Shop name, welcome text and image, support contact, maintenance mode

You pay ProxyZen the wholesale price from your ProxyZen balance; your customers pay you. The difference is your profit.

### Install (Linux, one command)
```bash
bash <(curl -fsSL https://proxyzen.net/bot/install.sh)
```
Update later: `bash <(curl -fsSL https://proxyzen.net/bot/install.sh) --update`

### Manual install (Linux, macOS, Windows)
```bash
git clone <this repository> proxyzen-shop && cd proxyzen-shop
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # BOT_TOKEN, ADMIN_IDS, DEFAULT_LANG
python bot.py
```

### You will need
1. A bot token from [@BotFather](https://t.me/BotFather) and your Telegram ID ([@userinfobot](https://t.me/userinfobot))
2. A ProxyZen account, an API key (dashboard → API) and a funded balance — [sign up](https://proxyzen.net/cabinet/register)
3. A [@CryptoBot](https://t.me/CryptoBot) token (Crypto Pay → My Apps), a [NOWPayments](https://nowpayments.io) API key or your own payment method

### Add your own payment method
Copy `app/payments/_template.py`, implement `create()` and `statuses()`, add the class to `PROVIDERS` in `app/payments/__init__.py`. It appears in `/admin` and for customers.

### Links
- Website: https://proxyzen.net
- API documentation: https://proxyzen.net/en/api
- Support: [@proxyzen_agent](https://t.me/proxyzen_agent)

---

## Русский

Telegram-магазин прокси на API [ProxyZen](https://proxyzen.net): IPv4, IPv6, резидентские и мобильные. Python 3.9+, без Docker.

### Что нового в 2.2.2
- Важное исправление: криптоплатежи NOWPayments зачисляются по фактически полученной сумме и после окончательного подтверждения. Если принимаете NOWPayments, обновите бота.

### Что нового в 2.2.1
- Резидентские: все страны в списке. Если в стране сейчас нет IP в сети, бот предупреждает об этом. Трафик за такие попытки не списывается.
- Сам подставляет регион там, где страна работает только вместе с регионом.

### Что нового в 2.2.0
- Резидентские: новый шлюз. Адрес и порты бот берёт из самого плана, обновлять бота при смене адреса больше не нужно.
- У покупателя один план резидентских: один адрес, логин и пароль.
- Сам подставляет город там, где регион работает только вместе с городом.

### Что нового в 2.1.1
- Исправлено: карточка пользователя в админке («Пользователи») снова открывается после поиска.
- Если пользователь не найден, бот подсказывает, что тот должен сначала нажать /start, и ждёт следующий ID — поиск открывать заново не нужно.
- В поиске можно отправить и ссылку t.me/username.

### Что нового в 2.1.0
- Новая платёжка: оплата российскими картами и через СБП — [Enot](https://enot.io) (ID кассы и секретный ключ; вебхук не нужен).

### Что нового в 2.0.3
- Всё меню — кнопками под сообщением (inline), а не внизу экрана: их видно сразу на любом телефоне.
- Во всех разделах кнопки «‹ Назад» и «🏠 Главное меню».
- Кнопка смены языка в главном меню (русский ⇄ английский).
- Команда `/menu` в синей кнопке «Menu» Telegram.
- Оплата криптой через [NOWPayments](https://nowpayments.io): адрес, сумма и QR-код прямо в боте (USDT, BTC, ETH, TON и др.).
- Напоминание о продлении за 48 часов и уведомление, когда заканчивается трафик резидентских/мобильных.

### Что нужно
- Токен бота от [@BotFather](https://t.me/BotFather)
- Ваш Telegram ID ([@userinfobot](https://t.me/userinfobot))
- API-ключ ProxyZen (кабинет → API) и пополненный баланс ProxyZen
- Токен [@CryptoBot](https://t.me/CryptoBot) (Crypto Pay → My Apps), API-ключ [NOWPayments](https://nowpayments.io) или своя платёжная система

### Установка
Linux, одной командой (бот запустится как служба `proxyzen-bot`):
```bash
bash <(curl -fsSL https://proxyzen.net/bot/install.sh)
```
Обновление: `bash <(curl -fsSL https://proxyzen.net/bot/install.sh) --update`

Вручную (Linux, macOS, Windows):
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # BOT_TOKEN, ADMIN_IDS, DEFAULT_LANG (en)
python bot.py
```

### Админка (`/admin`)
- **Цены** — закупка ProxyZen, ваша цена и прибыль: IPv4/IPv6 по срокам, резидентские и мобильные за 1 ГБ; своя цена или наценка.
- **Настройки** — название, приветствие и картинка `/start`, поддержка, ключ ProxyZen, мин. пополнение, реферальный %, техработы.
- **Платёжные системы** — ключи CryptoBot и ваших платёжек.
- **Статистика, рассылка, пользователи** (баланс, бан, сообщение).

### Своя платёжная система
Скопируйте `app/payments/_template.py`, реализуйте `create()` и `statuses()`, добавьте класс в `PROVIDERS` в `app/payments/__init__.py`. Платёжка появится в `/admin` и у клиентов.

---

**License:** free to use and modify for running your own shop on ProxyZen. See [LICENSE](LICENSE).
