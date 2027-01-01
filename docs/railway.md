<!-- coderabbit-ai-generated:v1 -->

# Railway မှာ More Stars တင်နည်း

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:614d64f8eed8b1ef49402410a327d1246d84e7e8b30eb46b12131fd280c6cd9f -->

Railway မှာ app service တစ်ခုကို run ပြီး သင့် MongoDB Atlas cluster ကို ချိတ်ပါ။ App service က Mini App၊ API၊ admin panel နဲ့ Telegram bot polling ကို အတူ run ပေးပါတယ်။ OTP session နဲ့ polling အတွက် app replica တစ်ခုထားပါ။

<!-- /coderabbit-ai-generated:v1 -->

## ၁။ Project နဲ့ domain ထည့်ပါ

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:49b1297de645f330bf84d2afe7fdc898a68fc570bfcdb5cb931f377406613f4e -->

1. @BotFather မှာ bot အသစ်ဖန်တီးပြီး bot token ကို ယူပါ။ App က bot username ကို Telegram မှ အလိုအလျောက် ယူပါတယ်။

<!-- /coderabbit-ai-generated:v1 -->
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:97f6ac73edba75bbfa1df0791af4527fa0f053733165a8cb5531ab6f084a3241 -->

2. Railway project ထဲမှာ GitHub က `epic-pvp` ကို app service အဖြစ် ထည့်ပါ။ ဒီပြင်ဆင်မှုပါတဲ့ branch ကို ရွေးပြီး Root Directory ကို repo root အတိုင်းထားပါ။ Root `railway.toml` က Dockerfile နဲ့ Python start command ကို သတ်မှတ်ပြီး Railway ပေးတဲ့ `PORT` ကို သုံးပါတယ်။

`exec: "node": executable file not found` ပေါ်လျှင် service → Settings → Deploy ထဲက Node start command အဟောင်းကို ဖယ်ရှားပါ။ နောက်ဆုံး commit ပါသည့် branch ကို ရွေးပြီး deployment အသစ်လုပ်ပါ။ Deployment details ၏ effective config မှာ repo root `railway.toml` ကို အသုံးပြုထားကြောင်း စစ်ပါ။ Dashboard settings ပေါ်တွင် configuration file က override လုပ်သော်လည်း deployment အဟောင်းကို မပြောင်းပါ။

<!-- /coderabbit-ai-generated:v1 -->
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f99e2ff8c073dd0d28214e31de700fd4c282b6efda044d7cc4187130cb2260fb -->

3. Atlas မှာ database user ရဲ့ password ကို အသစ်ပြောင်းပြီး Drivers connection URI ကို ကူးပါ။ Database user ကို ရွေးထားတဲ့ database အတွက် readWrite access ပေးပြီး Atlas Network Access မှာ Railway ရဲ့ outbound IP ကို ခွင့်ပြုပါ။
4. App service → Settings → Networking မှာ Generate Domain လုပ်ပါ။
5. App service → Variables မှာ အောက်က နမူနာအတိုင်း ဖြည့်ပါ။

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:0356f55a8469e41111f6ef3293d87631ab3c44d60d4fab2728ee396032696f3d -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:00211ec599db9211295b40f0554857e82aec34782b07a293a9770f1f730711f7 -->

```dotenv
BOT_TOKEN=YOUR_BOTFATHER_TOKEN
MONGODB_URI=YOUR_MONGODB_ATLAS_URI
TG_OWNER_ID=YOUR_NUMERIC_TELEGRAM_USER_ID
```

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a4baaf289fc554b13f4d478e40603d0e5bd0730128fb5a3ed5af6d21492aea00 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:78e7ac5b3261139ade197971f88f26fb4c160a2ca95557e801b82ebd4bbb0218 -->

သုံးခုသာ ထည့်လျှင် app၊ bot နဲ့ owner panel ကို run နိုင်ပါတယ်။ `MONGODB_URI` ကို Railway Variables ထဲမှာသာ ထည့်ပါ။ Default database name က `more_stars` ပါ။ `TG_OWNER_ID` မှာ ကိုယ်ပိုင် Telegram account ရဲ့ numeric ID ထည့်ပါ။ Railway public domain ကို app က အလိုအလျောက် သုံးပါတယ်။ PostgreSQL data အဟောင်းကို အလိုအလျောက် မရွှေ့ပါ။

Payment နဲ့ Stars/Gift delivery စလုပ်ဖို့ provider credentials လိုပါတယ်။ မပြည့်သေးရင် payment buttons မရနိုင်ဘဲ အော်ဒါအသစ်ကို server က ငြင်းပါမယ်။ Owner panel မှာ payment enable လုပ်ရုံနဲ့ credentials မပြည့်ဘဲ ငွေကောက်၍ မရပါ။ [Optional variables](optional-env.md) မှာ setup အသေးစိတ် ကြည့်ပါ။

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:057709fba5bd50d9071a6dade7bf7e52e263110826fa990f535abb369eea68f6 -->

6. Deployment အသစ်မှာ `https://YOUR-APP.up.railway.app/healthz` က HTTP `200` နဲ့ `{"status":"ok"}` ပြန်တာ စစ်ပါ။ App စတင်ချိန်မှာ database schema ကို ပြင်ဆင်ပါတယ်။

Healthcheck logs မှာ `/api/healthz` ကို စစ်ပြီး HTTP `404` ပြနေလျှင် Railway service settings ရဲ့ HTTP healthcheck path ကို `/healthz` ပြောင်းပြီး deploy အသစ်လုပ်ပါ။ Repo ရဲ့ `railway.toml` က `/healthz` ကို သတ်မှတ်ထားပါတယ်။ ပြင်ဆင်ပြီးသား branch မှာ `/api/healthz` ကိုလည်း လက်ခံပါတယ်။

<!-- /coderabbit-ai-generated:v1 -->
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:cb3e598abaca07281b011e8fae4433d33af13d0e7934c19139d68c3ffef44556 -->

7. @BotFather မှာ `/newapp` နဲ့ bot ကိုရွေးပါ။ Web App URL အဖြစ် Railway ကပေးတဲ့ HTTPS domain ကိုထည့်ပြီး short name ကို `app` လို့ သတ်မှတ်ပါ။ Bot ဆီ `/start` ပို့ပြီး Open App ခလုတ်ကနေ ဝင်ပါ။ Short name မတူရင် optional `TG_MINI_APP_SHORT_NAME` ကို အဲဒီနာမည်နဲ့ သတ်မှတ်ပါ။

<!-- /coderabbit-ai-generated:v1 -->

## ၂။ Owner / Admin

| Setting | ဘာလုပ်ပေးလဲ |
| --- | --- |
| `TG_OWNER_ID` | သတ်မှတ်ထားတဲ့ owner account က admin OTP၊ notifications/reports နဲ့ bot admin commands ရပါတယ်။ |
| `ADMIN_CHAT_ID` | ယုံကြည်ရတဲ့ admin တွေရဲ့ numeric ID တွေကို comma ခြားပြီး ထည့်နိုင်ပါတယ်။ ဥပမာ `123456789,234567890`။ Owner တစ်ယောက်ပဲဆို ဗလာထားပါ။ |

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:fb6a859e7b978478e78178aeb398cccbbb3ef8e1e882829a4e47061507724563 -->

Telegram မှာ အတည်ပြုထားတဲ့ owner session မှာ Store controls နဲ့ Orders ကို အသုံးပြုနိုင်ပါတယ်။ OTP နဲ့ ဝင်တဲ့ admin တွေက မူလ admin menu တွေကို ဆက်သုံးနိုင်ပါတယ်။

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a8f341057c937c68e48c688b9e72772d86e420e165208dac5cb203181c87d097 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:b849dbe250670e81eca814e42e055f2da742459095e8314b34479bb244470d44 -->

Telegram အတည်ပြုထားတဲ့ owner က Mini App → Profile → Owner panel ကနေ login form နဲ့ OTP မလိုဘဲ ဝင်နိုင်ပါတယ်။ အောက်ပါ OTP လမ်းကြောင်းက browser မှ တိုက်ရိုက်ဝင်သူနဲ့ အခြား admin တွေအတွက် ဖြစ်ပါတယ်။ [Owner လမ်းညွှန်](owner-guide.md) ကို ကြည့်ပါ။

<!-- /coderabbit-ai-generated:v1 -->

1. Owner/admin account တစ်ခုစီက bot ကို private chat မှာ `/start` ပို့ပါ။

<!-- /coderabbit-ai-generated:v1 -->
2. `https://YOUR-APP.up.railway.app/admin/panel` ကိုဖွင့်ပြီး OTP တောင်းပါ။
3. Bot ကပို့တဲ့ ၆ လုံးကုဒ်ကို ထည့်ပါ။ ပုံမှန် ၅ မိနစ်အတွင်း တစ်ကြိမ်သုံးနိုင်ပါတယ်။ မှား ၅ ကြိမ်ဆို ကုဒ်သက်တမ်းကုန်တဲ့အထိ စောင့်ရပါတယ်။ Restart/redeploy ဖြစ်ရင် ပြန် login ဝင်ပါ။
4. Panel ကနေ prices၊ promotions၊ bonuses၊ gifts၊ reports၊ audit နဲ့ raffle ကို စီမံနိုင်ပါတယ်။ Telegram မှာ `/info`၊ `/today`၊ `/report` နဲ့ ကြည့်နိုင်ပြီး `/promo`၊ `/grant`၊ `/broadcast` က စီမံရေး commands တွေပါ။

OTP မရရင် Telegram ID၊ bot token၊ bot private chat `/start` ပို့ပြီးတာနဲ့ service logs ကို စစ်ပါ။ Bot token တစ်ခုတည်းကို Railway အပြင် တခြား polling process မှာ မသုံးပါနဲ့။

## ၃။ Payment နဲ့ delivery ကို လိုမှ ထည့်ပါ

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:38321283de0951dfc1fd6af383fbe39690c7a30658039a594023734f5384228b -->

| Feature | Variables / Setup |
| --- | --- |
| Crypto Pay | `CRYPTOBOT_TOKEN` နဲ့ environment ကိုက်ညီတဲ့ `CRYPTO_PAY_API_URL`။ Provider webhook URL: `/webhook/crypto` |
| Platega | `PLATEGA_MERCHANT_ID`, `PLATEGA_SECRET`, `PLATEGA_WEBHOOK_TOKEN`, provider config အလိုက် signing secret/IP allowlist။ Webhook URL: `/webhook/platega/<token>` |
| TON Connect နှင့် MMK မှ TON ပို့ခြင်း | `TON_WALLET_MNEMONICS` နှင့် `TON_WALLET_ADDRESS`။ လိုအပ်ရင် `TONCENTER_API_KEY`။ |
| Stars delivery (Fragment) | TON owner wallet settings နှင့် `FRAGMENT_COOKIES` JSON သို့မဟုတ် individual cookie variables။ |
| Gift delivery | `PYROFORK_API_ID`, `PYROFORK_API_HASH`, `PYROFORK_SESSION_STRING` သို့မဟုတ် persistent volume မှာ session file ထားပြီး `PYROFORK_SESSION_DIR` + `PYROFORK_SESSION`။ |
| Support / Channel buttons | `TG_SUPPORT_URL`, `TG_CHANNEL_URL` ကို ကိုယ့် Telegram links နဲ့ ဖြည့်ပါ။ |

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a8052084740bd346d291800e565a1b8e296dcd49184f5f1fd194b9bfb91ca881 -->

Payment နဲ့ delivery credentials မပြည့်စုံရင် app ဖွင့်တာနဲ့ admin login ကို အရင်စမ်းပါ။ Credentials ဖြည့်ပြီးနောက် customer တွေဆီ link မဖြန့်ခင် သုံးမယ့် channel ကို စမ်းသပ် order တစ်ခုနဲ့ payment မှ delivery အထိ စစ်ပါ။

<!-- /coderabbit-ai-generated:v1 -->

## ၄။ Local run

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:999af2825619f029f372e366d91ed68d767aada73e0ec9c84402555775bd8902 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:7172b8d75d59a42adfafe116475051b1f6b6c54a8f11aa67ca0fe17b42b1710f -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:5771468a9d657adeb56e1d795ea595e10f2dcd5ff03684a10dcaf8469af08628 -->

Local `.env` မှာ `BOT_TOKEN`, `MONGODB_URI`, `TG_OWNER_ID` ကို ဖြည့်ပါ။ `MONGODB_DB` မထည့်လျှင် `more_stars` ကို သုံးပါတယ်။ Local MongoDB သုံးရင် transactions ပံ့ပိုးတဲ့ replica set ဖြစ်ရပါမယ်။

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 --> <!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f93441b4b9da1098143f5bf84d561f00c1561667310bbce9b0e09c3f5d1d74ad -->

Root `.env` ကို `.env.example` ကနေ ကူးပြီး variables များ ဖြည့်ပါ။ Local Mini App အတွက် public HTTPS `MINI_APP_URL` လိုပါတယ်။

<!-- /coderabbit-ai-generated:v1 -->

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

`http://127.0.0.1:8000/` နဲ့ `/healthz` ကို စစ်ပါ။ Telegram Mini App နဲ့ admin cookie အတွက် HTTPS domain ကို သုံးပါ။ `python -m pytest` နဲ့ backend tests ကို run နိုင်ပါတယ်။

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:9f662b9fe972771ea5f753fdf4c3a7bb32682070f041c3be7f0958947cef3c60 -->

Docs: [MongoDB Atlas network access](https://www.mongodb.com/docs/atlas/security/ip-access-list/) · [Railway Variables](https://docs.railway.com/variables) · [Railway Healthchecks](https://docs.railway.com/deployments/healthchecks)

<!-- /coderabbit-ai-generated:v1 -->
