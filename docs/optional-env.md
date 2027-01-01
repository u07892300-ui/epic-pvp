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

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:8e01d55280bd040531317d26bc5a9f35f79b1edb0cae25f623ee11fcffeb0172 -->

- **Owner:** Owner panel → **MMK balances** မှာ **MMK per 1 TON** ကို ပြင်ပြီး **Save TON rate** နှိပ်ပါ။ မပြောင်းခင် default က 4,300 MMK ဖြစ်ပါတယ်။ Customer အတွက် အနည်းဆုံးဝယ်ယူမှုက လက်ရှိနှုန်း၏ 0.1 TON ဖြစ်ပြီး ကျပ်ပြည့်သို့ အပေါ်ဘက်ယူပါတယ်။ Telegram numeric ID နဲ့ customer ရှာပြီး MMK ထည့်၊ နှုတ်နိုင်ပါတယ်။

<!-- /coderabbit-ai-generated:v1 -->
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:78288ad6a2b218a0f4ba8578b3c06c27bc3c0596f4dfa720d692c758634bb7d8 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:cc8afb9eff4dec52777ac36d7191c89e905f94af0a1e49e3a152b9bb80a4d8ff -->

- **Customer:** Profile → **MMK balance → Buy TON** မှာ လက်ရှိ TON ဈေးနဲ့ ရမည့် TON ပမာဏကို ပြပါတယ်။ အော်ဒါမတင်မီ ဈေးပြောင်းသွားလျှင် ဈေးအသစ်ကို စစ်ပြီး ပြန်အတည်ပြုရပါမယ်။ MMK ပမာဏနဲ့ လက်ခံမယ့် mainnet wallet ကို အတည်ပြုမှ လက်ကျန် နှုတ်ပါတယ်။

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:788099e611e71ae5127d9c394c905a14fb45618e469781ee944965f756410fb4 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ce778a751ea5112e945437f94d7d24449afa49e05af63f27d635b8d00e1d830f -->

- **Railway:** `TON_WALLET_MNEMONICS` နဲ့ `TON_WALLET_ADDRESS` ကို တူညီတဲ့ mainnet owner wallet အတွက် ဖြည့်ပါ။ App က ပုံမှန် v2r1–v4r2 နဲ့ W5 (v5r1) address တွေကို mnemonic နဲ့ တိုက်စစ်ပါတယ်။ @walt သုံးရင် recovery phrase ရှိတဲ့ **DeFi Account** ရဲ့ address ကို သုံးပါ။ Owner wallet မှာ TON နဲ့ network fee လုံလောက်အောင် ထားပါ။ Custom `TONCENTER_BASE_URL` သုံးရင် TON Center v2 (W5 ပို့ရန်) နဲ့ v3 (အတည်ပြုရန်) ကို ပံ့ပိုးတဲ့ base URL သုံးပါ။ App replica တစ်ခုထားပြီး Owner Panel → Store controls မှာ **Accept new orders** နဲ့ **TON Wallet payments** ကို ဖွင့်ထားပါ။

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4c938030c2bd61d3a2dec9a4a5aee946794e2ae273db463f6bcd404be3887429 -->

- **လွှဲမှုကို စစ်ရန်:** TON မပို့ရသေးဘဲ **Queued** ဖြစ်နေတာ ၁ မိနစ်ပြည့်ရင် အော်ဒါကို ပယ်ဖျက်ပြီး MMK ကို လက်ကျန်ထဲ အလိုအလျောက် ပြန်ထည့်ပါတယ်။ Owner ကလည်း Queued ဖြစ်နေစဉ် **Cancel and refund** နှိပ်နိုင်ပါတယ်။ လွှဲမှုစတင်ပြီးသားဆိုရင် chain မှာ ဆက်စစ်ပြီး အတည်ပြုမှ **Sent** ပြပါတယ်။ **Needs review** ဖြစ်လာရင် reference၊ wallet နဲ့ ပမာဏကို blockchain မှာ စစ်ပါ။

<!-- /coderabbit-ai-generated:v1 -->

## Payment နှင့် delivery

<!-- /coderabbit-ai-generated:v1 -->

ဆိုင်ကို မျှဝေမီ လက်တွေ့ payment မှ delivery အထိ test လုပ်ပါ။ Configuration ဖြည့်ထားကြောင်း စစ်ခြင်းသည် provider connection အလုပ်လုပ်ကြောင်း အာမခံချက် မဟုတ်ပါ။

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:277b3c4e400dd26b34f7e57ee476968589c3cd2febb3351d51029ff460b89f63 -->

- **Stars delivery:** အထက်ပါ TON owner wallet settings အပြင် `FRAGMENT_COOKIES` JSON၊ `FRAGMENT_COOKIES_JSON` path သို့မဟုတ် `FRAGMENT_COOKIE_STEL_*` cookie များ လိုပါတယ်။ TON ဝယ်ပြီး user wallet ဆီပို့ရန် Fragment cookies မလိုပါ။

<!-- /coderabbit-ai-generated:v1 -->
- **Gift delivery:** `PYROFORK_API_ID`, `PYROFORK_API_HASH`, `PYROFORK_SESSION_STRING` သို့မဟုတ် persistent volume ပေါ်ရှိ `PYROFORK_SESSION` file နှင့် `PYROFORK_SESSION_DIR`။ Optional `PYROFORK_NO_UPDATES` နဲ့ `GIFT_RETRY_INTERVAL_SEC`, `GIFT_RETRY_MAX_ATTEMPTS`။
- **Crypto Pay:** `CRYPTOBOT_TOKEN` နဲ့ သင့် account/environment ကိုက်ညီသော `CRYPTO_PAY_API_URL`။ Default က testnet ဖြစ်ပါတယ်။
- **Platega:** `PLATEGA_MERCHANT_ID`, `PLATEGA_SECRET`, `PLATEGA_WEBHOOK_TOKEN`။ လိုအပ်လျှင် `PLATEGA_WEBHOOK_SIGNING_SECRET`, `PLATEGA_WEBHOOK_IP_ALLOWLIST`, `PLATEGA_RETURN_URL`, `PLATEGA_FAIL_URL` နဲ့ `PLATEGA_PAYMENT_METHOD`။
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4f79171773e22aa19ac4d62ef74b6392fd41b89dbc2f96596cbb97f69c9f51a2 -->

- **TON Connect:** `TON_WALLET_MNEMONICS` နှင့် `TON_WALLET_ADDRESS`၊ လိုအပ်လျှင် `TONCENTER_API_KEY` နှင့် `TONCENTER_BASE_URL`။

<!-- /coderabbit-ai-generated:v1 -->
- **Gift payment via Telegram Stars:** bot token နဲ့ gift delivery setup လိုပါတယ်။ Optional `TELEGRAM_STARS_PROVIDER_TOKEN`, `TG_STARS_ORDER_TTL_MIN`။

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:078bc65e7ffa8fd8233c1b2ff3ecccba9c9e466df0b047af86d451673314bd38 -->

Stars နဲ့ gifts အတွက် သက်ဆိုင်ရာ delivery setup နှင့် ရွေးထားသည့် payment provider နှစ်မျိုးလုံး configure လုပ်ပြီးမှ checkout ရရှိပါမယ်။ Owner panel ၏ Store controls က သီးခြား ဖွင့်ပိတ်နိုင်ပါတယ်။ အရင်က ပြုလုပ်ထားသော payment နဲ့ delivery တွေကို configuration အပြောင်းအလဲက ဖျက်မပစ်ပါ။

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:3159157d731e99c0c9d604199525ab86dbd2043bc41b45c0106eb38b0a0085c0 -->

**Stars pricing:** ပမာဏတစ်ခုစီအတွက် Fragment ၏ public quote ကို ရယူပြီး 15% ပေါင်း၍ TON နဲ့ပြပါတယ်။ Quote ကို 60 seconds cache လုပ်ပြီး app က အချိန်မှန် ပြန်စစ်ပါတယ်။ Promo ရှိလျှင် ထပ်လျှော့ပါမယ်။ Crypto/SBP/Card တွင် TON မှ ငွေကြေးပြောင်းနှုန်းကို သုံးပြီး provider မှ ကောက်မည့်ငွေကို ပြပါမယ်။

**Stars ကို TON Wallet နဲ့ဝယ်ရန်:** Profile မှာ Mainnet TON wallet ချိတ်ပြီး checkout မှာ TON Wallet ကိုရွေးပါ။ Wallet ထဲမှာ ပြထားတဲ့ငွေပမာဏ၊ ဆိုင်လိပ်စာနဲ့ အော်ဒါမှတ်ချက်ကို စစ်ပြီး အတည်ပြုပါ။ Network fee သီးခြားရှိနိုင်ပါတယ်။ Server က TON Center v3 မှာ ပို့သူ၊ လက်ခံသူ၊ ပမာဏနဲ့ အော်ဒါမှတ်ချက် တိုက်စစ်ပြီးမှ Fragment ဆီ ဝယ်ယူမှုလွှဲပါတယ်။ Fragment ဆီ ငွေရောက်ကြောင်း အတည်ပြုနိုင်ပေမယ့် Stars တကယ်ဝင်မဝင်ကို လက်ခံသူရဲ့ Telegram မှာ စစ်ပါ။

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:c5a506e7765f1cd0c45bbd93aa3d36fe4701c855124f9ec51222d991930ffe89 -->

`TON_WALLET_ADDRESS` သည် `TON_WALLET_MNEMONICS` က ဖော်ပြသော mainnet owner wallet နှင့် တူရပါမယ်။ Config ဟောင်းတွင် `FRAGMENT_WALLET_MNEMONICS`, `FRAGMENT_WALLET_VERSION` နှင့် `TONCONNECT_WALLET_ADDRESS` ကို ဆက်သုံးနိုင်ပါတယ်။ Setting အသစ်ထဲက တစ်ခုခု ဖြည့်ထားလျှင် အသစ်နှစ်ခုလုံး လိုပါတယ်။ Owner wallet မှာ network fees အတွက် TON အပိုထားပါ။ မသေချာသော Fragment လွှဲမှုကို app က ထပ်မလွှဲပါ။

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:25f2ff2db0fa781afcd4ef29e41250f13a36569feccb481d07c75defd29adefc -->

Fragment quote မရလျှင် Stars checkout ကို ယာယီပိတ်ပါတယ်။ ဈေးပြောင်းလျှင် ဈေးအသစ်ကို စစ်ပြီး ထပ်အတည်ပြုရပါမယ်။ Public quote၊ delivery၊ network fee၊ bonus နဲ့ exchange rate တို့ကြောင့် 15% အမြတ် အာမခံချက်မဟုတ်ပါ။ Wallet ချိတ်ခြင်းသည် ငွေပို့ခြင်း မဟုတ်ပါ။ TON checkout အတွက် TON owner wallet နဲ့ Stars delivery setup လိုပါတယ်။

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:b0305cc998a5405c9b0482cfcb8bfd86f7cf4824bc11212de726267985427c76 -->

Application ကို Railway ကနေ run လျှင် domain ကို Settings → Networking မှာ အရင် Generate လုပ်ပြီး BotFather `/newapp` နဲ့ `app` short name ကို တစ်ကြိမ် register လုပ်ရပါမယ်။ Local development မှာ `MINI_APP_URL` လိုနိုင်ပါတယ်။

<!-- /coderabbit-ai-generated:v1 -->