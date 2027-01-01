<!-- coderabbit-ai-generated:v1 -->

# Railway မှာ More Stars တင်နည်း

Railway မှာ app service တစ်ခုနဲ့ PostgreSQL service တစ်ခု လိုပါတယ်။ App service က Mini App၊ API၊ admin panel နဲ့ Telegram bot polling ကို အတူ run ပေးပါတယ်။ Plan ရွေးရင် app နဲ့ PostgreSQL နှစ်ခုလုံးကို အဆက်မပြတ် run နိုင်တဲ့ plan ကို ရွေးပါ။ App ကို replica **တစ်ခု** ထားပါ။ OTP/session တွေက process memory ထဲမှာရှိပြီး bot polling နဲ့ background jobs ကို process တစ်ခုကပဲ run ရပါတယ်။

## ၁။ Project နဲ့ domain ထည့်ပါ

1. @BotFather မှာ bot အသစ်ဖန်တီးပြီး bot token နဲ့ username ကိုယူပါ။ Mini App short name ကို `app` လို့သုံးနိုင်ပါတယ်။
2. Railway project ထဲမှာ GitHub က `epic-pvp` ကို app service အဖြစ် ထည့်ပါ။ ဒီပြင်ဆင်မှုပါတဲ့ branch ကို ရွေးပြီး Root Directory ကို repo root အတိုင်းထားပါ။ Start Command ကို မဖြည့်ပါနဲ့။ Root `Dockerfile` က Railway ပေးတဲ့ `PORT` ကို သုံးပါတယ်။
3. အဲဒီ project/environment ထဲမှာ PostgreSQL ထည့်ပါ။ အောက်က နမူနာမှာ service name က `Postgres` ဖြစ်ပါတယ်။
4. App service → Settings → Networking မှာ Generate Domain လုပ်ပါ။ PostgreSQL service ကို app က private network ကနေ ချိတ်ပါတယ်။
5. App service → Variables → Raw Editor မှာ အောက်ကနမူနာကို ကိုယ့်တန်ဖိုးတွေနဲ့ ဖြည့်ပြီး deploy လုပ်ပါ။

```dotenv
BOT_TOKEN=YOUR_BOT_TOKEN
TG_BOT_USERNAME=your_bot_username
TG_MINI_APP_SHORT_NAME=app
TG_OWNER_ID=YOUR_NUMERIC_TELEGRAM_USER_ID
ADMIN_CHAT_ID=
MINI_APP_URL=https://YOUR-APP.up.railway.app
ALLOW_UNVERIFIED_INITDATA=false
POSTGRES_HOST=${{Postgres.PGHOST}}
POSTGRES_PORT=${{Postgres.PGPORT}}
POSTGRES_USER=${{Postgres.PGUSER}}
POSTGRES_PASSWORD=${{Postgres.PGPASSWORD}}
POSTGRES_DB=${{Postgres.PGDATABASE}}
```

PostgreSQL service name မတူရင် reference မှာ အဲဒီ service name ကို အစားထိုးပါ။ `TG_OWNER_ID` က ကိုယ်ပိုင် Telegram account ရဲ့ numeric user ID ပါ။ `@username`၊ bot ID သို့မဟုတ် group ID မဟုတ်ပါ။ Local မှာ `.env.example` ကို template အဖြစ်သုံးပါ။ Railway မှာတော့ secrets တွေကို Variables ထဲမှာပဲ ထားပါ။ `API_AUTH_KEY` က ယုံကြည်ထားတဲ့ server client အတွက်သာ သုံးတဲ့ optional secret ဖြစ်ပြီး Mini App အတွက် မလိုပါ။

6. Deploy logs အဆင်ပြေပြီး `https://YOUR-APP.up.railway.app/healthz` က `{"status":"ok"}` ပြန်တာ စစ်ပါ။ App စတင်ချိန်မှာ database schema ကို ပြင်ဆင်ပါတယ်။
7. @BotFather မှာ `/newapp` နဲ့ bot ကိုရွေး၊ Web App URL အဖြစ် Railway domain ကိုထည့်ပြီး short name ကို `TG_MINI_APP_SHORT_NAME` နဲ့ တူအောင်ထားပါ။ Bot ဆီ `/start` ပို့ပြီး Open App ခလုတ်ကနေ ဝင်ပါ။ Browser မှာ domain ဖွင့်ရင် စာမျက်နှာကို ကြည့်နိုင်ပေမယ့် ဝယ်ယူမှုကို Telegram ထဲကနေ စမ်းပါ။

## ၂။ Owner / Admin

| Setting | ဘာလုပ်ပေးလဲ |
| --- | --- |
| `TG_OWNER_ID` | သတ်မှတ်ထားတဲ့ owner account က admin OTP၊ notifications/reports နဲ့ bot admin commands ရပါတယ်။ |
| `ADMIN_CHAT_ID` | ယုံကြည်ရတဲ့ admin တွေရဲ့ numeric ID တွေကို comma ခြားပြီး ထည့်နိုင်ပါတယ်။ ဥပမာ `123456789,234567890`။ Owner တစ်ယောက်ပဲဆို ဗလာထားပါ။ |

Owner နဲ့ additional admins က panel မှာ permission တူပါတယ်။ Owner only permission သို့မဟုတ် admin subscription သီးသန့် မရှိပါ။

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a8f341057c937c68e48c688b9e72772d86e420e165208dac5cb203181c87d097 -->

Owner က Telegram Mini App → Profile → Owner panel ကနေလည်း ဝင်နိုင်ပါတယ်။ အသေးစိတ်နဲ့ panel menu ဥပမာတွေကို [Owner အသုံးပြုရန် လမ်းညွှန်](owner-guide.md) မှာကြည့်ပါ။

1. Owner/admin account တစ်ခုစီက bot ကို private chat မှာ `/start` ပို့ပါ။

<!-- /coderabbit-ai-generated:v1 -->
2. `https://YOUR-APP.up.railway.app/admin/panel` ကိုဖွင့်ပြီး OTP တောင်းပါ။
3. Bot ကပို့တဲ့ ၆ လုံးကုဒ်ကို ထည့်ပါ။ ပုံမှန် ၅ မိနစ်အတွင်း တစ်ကြိမ်သုံးနိုင်ပါတယ်။ မှား ၅ ကြိမ်ဆို ကုဒ်သက်တမ်းကုန်တဲ့အထိ စောင့်ရပါတယ်။ Restart/redeploy ဖြစ်ရင် ပြန် login ဝင်ပါ။
4. Panel ကနေ prices၊ promotions၊ bonuses၊ gifts၊ reports၊ audit နဲ့ raffle ကို စီမံနိုင်ပါတယ်။ Telegram မှာ `/info`၊ `/today`၊ `/report` နဲ့ ကြည့်နိုင်ပြီး `/promo`၊ `/grant`၊ `/broadcast` က စီမံရေး commands တွေပါ။

OTP မရရင် Telegram ID၊ bot token၊ bot private chat `/start` ပို့ပြီးတာနဲ့ service logs ကို စစ်ပါ။ Bot token တစ်ခုတည်းကို Railway အပြင် တခြား polling process မှာ မသုံးပါနဲ့။

## ၃။ Payment နဲ့ delivery ကို လိုမှ ထည့်ပါ

| Feature | Variables / Setup |
| --- | --- |
| Crypto Pay | `CRYPTOBOT_TOKEN` နဲ့ environment ကိုက်ညီတဲ့ `CRYPTO_PAY_API_URL`။ Provider webhook URL: `/webhook/crypto` |
| Platega | `PLATEGA_MERCHANT_ID`, `PLATEGA_SECRET`, `PLATEGA_WEBHOOK_TOKEN`, provider config အလိုက် signing secret/IP allowlist။ Webhook URL: `/webhook/platega/<token>` |
| TON Connect | `TONCONNECT_WALLET_ADDRESS` နဲ့ လိုအပ်ရင် `TONCENTER_API_KEY`။ Manifest က `MINI_APP_URL` ကို သုံးပါတယ်။ |
| Stars delivery (Fragment) | `FRAGMENT_WALLET_MNEMONICS` နဲ့ `FRAGMENT_COOKIES` JSON သို့မဟုတ် individual cookie variables။ Container ထဲမှာ ဖိုင်မထားရင် `FRAGMENT_COOKIES_JSON` ဗလာထားပါ။ |
| Gift delivery | `PYROFORK_API_ID`, `PYROFORK_API_HASH`, `PYROFORK_SESSION_STRING` သို့မဟုတ် persistent volume မှာ session file ထားပြီး `PYROFORK_SESSION_DIR` + `PYROFORK_SESSION`။ |
| Support / Channel buttons | `TG_SUPPORT_URL`, `TG_CHANNEL_URL` ကို ကိုယ့် Telegram links နဲ့ ဖြည့်ပါ။ |

Payment နဲ့ fulfillment credentials မပြည့်စုံရင် app ဖွင့်တာနဲ့ admin login ကို အရင်စမ်းပါ။ Payment methods ပေါ်နေနိုင်တာကြောင့် customer တွေဆီ link မဖြန့်ခင် သုံးမယ့် channel ကို စမ်းသပ် order တစ်ခုနဲ့ payment မှ delivery အထိ စစ်ပါ။

## ၄။ Local run

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:999af2825619f029f372e366d91ed68d767aada73e0ec9c84402555775bd8902 -->

Host ကနေ ချိတ်နိုင်တဲ့ local PostgreSQL တစ်ခုအရင်ဖွင့်ပါ။ PostgreSQL က local စက်ပေါ်မှာဆို `POSTGRES_HOST=127.0.0.1` လို့သတ်မှတ်ပါ။

<!-- /coderabbit-ai-generated:v1 --> Root `.env` ကို `.env.example` ကနေ ကူးပြီး Telegram settings နဲ့ DB host/port/password ကို ဖြည့်ပါ။

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

`http://127.0.0.1:8000/` နဲ့ `/healthz` ကို စစ်ပါ။ Telegram Mini App နဲ့ admin cookie အတွက် HTTPS domain ကို သုံးပါ။ `python -m pytest` နဲ့ backend tests ကို run နိုင်ပါတယ်။

Railway docs: [Dockerfiles](https://docs.railway.com/builds/dockerfiles) · [PostgreSQL](https://docs.railway.com/databases/postgresql) · [Variables](https://docs.railway.com/variables) · [Healthchecks](https://docs.railway.com/deployments/healthchecks)
