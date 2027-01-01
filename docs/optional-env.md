<!-- coderabbit-ai-generated:v1 -->

# Optional configuration

Railway မှာ ပုံမှန်စတင်ရန် `BOT_TOKEN`, `MONGODB_URI`, `TG_OWNER_ID` သာ လိုပါတယ်။ အောက်ပါ variables များကို မသုံးရင် မထည့်ပါနှင့်။ သုံးခုတည်းဖြင့် ငွေပေးချေမှု သို့မဟုတ် Stars/Gift ပို့ဆောင်မှု မပြီးနိုင်ပါ။

## Telegram နှင့် URL

- `TG_BOT_USERNAME` — အလိုအလျောက်ယူထားသည့် bot username ကို override လုပ်လိုလျှင်။
- `TG_MINI_APP_SHORT_NAME` — BotFather မှာ short name ကို `app` မဟုတ်ဘဲ အခြားတစ်ခုထားလျှင်။
- `MINI_APP_URL` — Railway public domain အစား custom HTTPS app URL သုံးလိုလျှင်။
- `TG_SUPPORT_URL`, `TG_CHANNEL_URL` — HTTPS support/channel links; owner panel မှာလည်း ပြောင်းနိုင်ပါတယ်။
- `ADMIN_CHAT_ID`, `ADMIN_OTP_TTL_MIN` — နောက်ထပ် admin IDs နှင့် OTP သက်တမ်း။
- `MONGODB_DB` — database name; default `more_stars`။

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:1651b84ef00e47e72f8a3e0144f55ba8801e8ac1cc74137f21385651b6b05cf5 -->

## MMK လက်ကျန်နှင့် TON ဝယ်ယူခြင်း

- **Owner:** Telegram မှ Owner panel → **MMK balances** ကို ဖွင့်ပါ။ Customer ၏ Telegram numeric ID ကို ရှာပြီး **Add MMK** သို့မဟုတ် **Deduct MMK**၊ ပမာဏနှင့် အကြောင်းရင်း ထည့်ပါ။ အပြောင်းအလဲကို မှတ်တမ်းမှာ ကြည့်နိုင်ပါတယ်။ MMK ကို ဘဏ်မှ အလိုအလျောက် လက်ခံပေးခြင်း မပါပါ။
- **Customer:** Profile မှာ TON mainnet wallet ချိတ်ပြီး **MMK balance → Buy TON** မှာ သုံးမည့် MMK ပမာဏကို ထည့်ပါ။ **4,300 MMK = 1 TON**၊ 2,150 MMK = 0.5 TON ဖြစ်ပါတယ်။ လွှဲမည့်ပမာဏကို nanoton အထိ အောက်ဘက်သို့ ဖြတ်တွက်ပါတယ်။ လက်ခံမည့်လိပ်စာနဲ့ ပမာဏကို အတည်ပြုမှ MMK လက်ကျန် နှုတ်ပါတယ်။
- **Railway:** `TONCONNECT_WALLET_ADDRESS` ကို `FRAGMENT_WALLET_MNEMONICS` နှင့် `FRAGMENT_WALLET_VERSION` က ညွှန်းတဲ့ mainnet owner wallet နဲ့ တူအောင် ထည့်ပါ။ `FRAGMENT_TESTNET=false` နှင့် `FRAGMENT_SEND_MODE=1` သို့မဟုတ် `3` သုံးပါ။ Owner wallet မှာ ဝယ်ယူမည့် TON နှင့် network fee အတွက် လုံလောက်တဲ့ TON ရှိရပါမယ်။ Custom `TONCENTER_BASE_URL` သုံးရင် mainnet v3 `walletStates` နှင့် `transactionsByMessage` လိုပါတယ်။ App replica တစ်ခုထားပြီး Owner Store controls မှာ checkout နှင့် TON Wallet ကို ဖွင့်ထားပါ။
- **လွှဲမှုကို စစ်ရန်:** TON ကို owner wallet မှ ပို့ပြီး chain မှာ အတည်ပြုမှ **Sent** ပြပါတယ်။ **Queued** ဖြစ်နေစဉ်သာ Owner က **Cancel and refund** နဲ့ MMK ပြန်ထည့်နိုင်ပါတယ်။ **Needs review** ဆိုရင် မှတ်တမ်းထဲက reference၊ wallet နဲ့ ပမာဏကို blockchain မှာ စစ်ပါ။ မသေချာတဲ့ အော်ဒါကို app က ထပ်မလွှဲပါ။

## Payment နှင့် delivery

<!-- /coderabbit-ai-generated:v1 -->

ဆိုင်ကို မျှဝေမီ လက်တွေ့ payment မှ delivery အထိ test လုပ်ပါ။ Configuration ဖြည့်ထားကြောင်း စစ်ခြင်းသည် provider connection အလုပ်လုပ်ကြောင်း အာမခံချက် မဟုတ်ပါ။

- **Stars delivery:** `FRAGMENT_WALLET_MNEMONICS` နဲ့ `FRAGMENT_COOKIES` JSON၊ `FRAGMENT_COOKIES_JSON` path၊ သို့မဟုတ် `FRAGMENT_COOKIE_STEL_DT`, `FRAGMENT_COOKIE_STEL_SSID`, `FRAGMENT_COOKIE_STEL_TOKEN`, `FRAGMENT_COOKIE_STEL_TON_TOKEN` ထဲမှ သက်ဆိုင်ရာ cookie များ လိုပါတယ်။ Optional `FRAGMENT_WALLET_VERSION`, `FRAGMENT_TESTNET`, `FRAGMENT_SEND_MODE`, `FRAGMENT_SHOW_SENDER`, `TONCENTER_API_KEY`, `TONCENTER_BASE_URL`။
- **Gift delivery:** `PYROFORK_API_ID`, `PYROFORK_API_HASH`, `PYROFORK_SESSION_STRING` သို့မဟုတ် persistent volume ပေါ်ရှိ `PYROFORK_SESSION` file နှင့် `PYROFORK_SESSION_DIR`။ Optional `PYROFORK_NO_UPDATES` နဲ့ `GIFT_RETRY_INTERVAL_SEC`, `GIFT_RETRY_MAX_ATTEMPTS`။
- **Crypto Pay:** `CRYPTOBOT_TOKEN` နဲ့ သင့် account/environment ကိုက်ညီသော `CRYPTO_PAY_API_URL`။ Default က testnet ဖြစ်ပါတယ်။
- **Platega:** `PLATEGA_MERCHANT_ID`, `PLATEGA_SECRET`, `PLATEGA_WEBHOOK_TOKEN`။ လိုအပ်လျှင် `PLATEGA_WEBHOOK_SIGNING_SECRET`, `PLATEGA_WEBHOOK_IP_ALLOWLIST`, `PLATEGA_RETURN_URL`, `PLATEGA_FAIL_URL` နဲ့ `PLATEGA_PAYMENT_METHOD`။
- **TON Connect:** `TONCONNECT_WALLET_ADDRESS`၊ လိုအပ်လျှင် `TONCENTER_API_KEY` နဲ့ `TONCENTER_BASE_URL`။
- **Gift payment via Telegram Stars:** bot token နဲ့ gift delivery setup လိုပါတယ်။ Optional `TELEGRAM_STARS_PROVIDER_TOKEN`, `TG_STARS_ORDER_TTL_MIN`။

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:078bc65e7ffa8fd8233c1b2ff3ecccba9c9e466df0b047af86d451673314bd38 -->

Stars နဲ့ gifts အတွက် သက်ဆိုင်ရာ delivery setup နှင့် ရွေးထားသည့် payment provider နှစ်မျိုးလုံး configure လုပ်ပြီးမှ checkout ရရှိပါမယ်။ Owner panel ၏ Store controls က သီးခြား ဖွင့်ပိတ်နိုင်ပါတယ်။ အရင်က ပြုလုပ်ထားသော payment နဲ့ delivery တွေကို configuration အပြောင်းအလဲက ဖျက်မပစ်ပါ။

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:3159157d731e99c0c9d604199525ab86dbd2043bc41b45c0106eb38b0a0085c0 -->

**Stars pricing:** ပမာဏတစ်ခုစီအတွက် Fragment ၏ public quote ကို ရယူပြီး 15% ပေါင်း၍ TON နဲ့ပြပါတယ်။ Quote ကို 60 seconds cache လုပ်ပြီး app က အချိန်မှန် ပြန်စစ်ပါတယ်။ Promo ရှိလျှင် ထပ်လျှော့ပါမယ်။ Crypto/SBP/Card တွင် TON မှ ငွေကြေးပြောင်းနှုန်းကို သုံးပြီး provider မှ ကောက်မည့်ငွေကို ပြပါမယ်။

**Stars ကို TON Wallet နဲ့ဝယ်ရန်:** Profile မှာ Mainnet TON wallet ချိတ်ပြီး checkout မှာ TON Wallet ကိုရွေးပါ။ Wallet ထဲမှာ ပြထားတဲ့ငွေပမာဏ၊ ဆိုင်လိပ်စာနဲ့ အော်ဒါမှတ်ချက်ကို စစ်ပြီး အတည်ပြုပါ။ Network fee သီးခြားရှိနိုင်ပါတယ်။ Server က TON Center v3 မှာ ပို့သူ၊ လက်ခံသူ၊ ပမာဏနဲ့ အော်ဒါမှတ်ချက် တိုက်စစ်ပြီးမှ Fragment ဆီ ဝယ်ယူမှုလွှဲပါတယ်။ Fragment ဆီ ငွေရောက်ကြောင်း အတည်ပြုနိုင်ပေမယ့် Stars တကယ်ဝင်မဝင်ကို လက်ခံသူရဲ့ Telegram မှာ စစ်ပါ။

`TONCONNECT_WALLET_ADDRESS` မှာ `FRAGMENT_WALLET_MNEMONICS` နဲ့ `FRAGMENT_WALLET_VERSION` က ညွှန်းတဲ့ owner wallet လိပ်စာတစ်ခုတည်း ထည့်ပါ။ `FRAGMENT_TESTNET=false` နဲ့ `FRAGMENT_SEND_MODE=1` (သို့မဟုတ် `3`) သုံးပါ။ Custom `TONCENTER_BASE_URL` သုံးရင် mainnet `/api/v3/transactionsByMessage` ပါရပါမယ်။ Owner wallet မှာ network fees၊ bonus နဲ့ ဈေးအပြောင်းအလဲအတွက် TON အပိုထားပါ။ ငွေလက်ခံပြီး Fragment လွှဲမှုမသေချာရင် app က ထပ်မလွှဲပါ။ Owner panel ရဲ့ Orders မှာ အော်ဒါနံပါတ်နဲ့ ရှာပြီး on-chain မှတ်တမ်းကို စစ်ပါ။

<!-- /coderabbit-ai-generated:v1 -->

Fragment quote မရလျှင် Stars checkout ကို ယာယီပိတ်ပါတယ်။ ဈေးပြောင်းလျှင် ဈေးအသစ်ကို စစ်ပြီး ထပ်အတည်ပြုရပါမယ်။ Owner panel ၏ Stars tier နှုန်းဟောင်းများသည် Stars checkout ကို မသက်ရောက်တော့ပါ။ Public quote format သည် Fragment ၏ အပြောင်းအလဲများအပေါ် မူတည်ပြီး delivery၊ network fee၊ bonus နဲ့ exchange rate တို့ကြောင့် 15% အမြတ် အာမခံချက်မဟုတ်ပါ။ Wallet ချိတ်ခြင်းသည် ငွေပို့ခြင်း မဟုတ်ပါ။ TON checkout အတွက် `TONCONNECT_WALLET_ADDRESS` နဲ့ Stars delivery setup လိုပါတယ်။

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:b0305cc998a5405c9b0482cfcb8bfd86f7cf4824bc11212de726267985427c76 -->

Application ကို Railway ကနေ run လျှင် domain ကို Settings → Networking မှာ အရင် Generate လုပ်ပြီး BotFather `/newapp` နဲ့ `app` short name ကို တစ်ကြိမ် register လုပ်ရပါမယ်။ Local development မှာ `MINI_APP_URL` လိုနိုင်ပါတယ်။

<!-- /coderabbit-ai-generated:v1 -->