<!-- coderabbit-ai-generated:v1 -->

# More Stars: Owner အသုံးပြုရန် လမ်းညွှန်

## Owner panel ဘယ်လိုဖွင့်မလဲ

1. Railway app service ရဲ့ Variables မှာ `TG_OWNER_ID` ကို owner ရဲ့ Telegram numeric user ID နဲ့ သတ်မှတ်ပါ။ `BOT_TOKEN`, `TG_BOT_USERNAME`, `TG_MINI_APP_SHORT_NAME`, `MINI_APP_URL` နဲ့ database settings တွေလည်း လိုပါတယ်။ [Railway setup](railway.md) ကို ကြည့်ပါ။
2. အဲဒီ Telegram account နဲ့ ကိုယ့် bot ဆီ private chat မှာ `/start` ပို့ပါ။ Bot က OTP ပို့နိုင်ဖို့ လိုပါတယ်။
3. Telegram ထဲက Mini App ဖွင့်ပြီး **Profile → Owner panel → Open panel** ကိုနှိပ်ပါ။ Mini App ဘာသာစကား Russian ရွေးထားရင် **Панель владельца → Открыть панель** လို့ ပြပါတယ်။
4. Panel မှာ code တောင်းပြီး bot ကပို့တဲ့ OTP ၆ လုံးကို ရိုက်ပါ။ ကုဒ်က ပုံမှန် ၅ မိနစ် သက်တမ်းရှိပြီး တစ်ကြိမ်ပဲ သုံးနိုင်ပါတယ်။ အမှား ၅ ကြိမ် ဖြစ်ရင် သက်တမ်းကုန်မှ အသစ်တောင်းပါ။ Restart/redeploy ပြီးရင် login ပြန်လုပ်ပါ။

ခလုတ်ကို Telegram က လက်မှတ်ထိုးထားတဲ့ user data နဲ့ owner ID တူမှ ပြပါတယ်။ Browser မှာ တိုက်ရိုက်ဖွင့်တာ၊ Telegram data မရတာ သို့မဟုတ် ID မတူတာဆို ခလုတ် မပေါ်ပါ။ ခလုတ်က panel login ကို အစားမထိုးပါ။ Panel URL ကို သိသူတိုင်း login စာမျက်နှာကို ဖွင့်နိုင်ပေမယ့် panel data နဲ့ admin actions အတွက် OTP လိုပါတယ်။

`ADMIN_CHAT_ID` မှာ ID ထပ်ထည့်ထားရင် အဲဒီ admins တွေကလည်း OTP လက်ခံပြီး panel ကို တိုက်ရိုက်ဝင်နိုင်ပါတယ်။ ခလုတ်ကိုတော့ `TG_OWNER_ID` အတွက်ပဲ ပြပါတယ်။ Owner တစ်ယောက်ပဲ panel ကို အသုံးပြုစေချင်ရင် `ADMIN_CHAT_ID` ကို ဗလာထားပါ။ လက်ရှိ app မှာ owner/admin permission အဆင့်ခွဲခြားမှုနဲ့ subscription plan သီးသန့် မရှိပါ။

## Owner panel မှာ ဘာတွေပါလဲ

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4d7dd9b0c9120a89bc535f8b392873d0b7511573a21a0818a7e247bef9f12dff -->

Mini App ၏ Profile → Language မှ English၊ မြန်မာ သို့မဟုတ် Russian ကို ရွေးပါ။ ထိုရွေးချယ်မှုကို owner panel နှင့် payment result စာမျက်နှာများတွင်လည်း အသုံးပြုပါသည်။ Admin ကိုယ်တိုင် ရိုက်ထည့်ထားသည့် စာသားနှင့် Telegram bot messages များသည် ၎င်းတို့၏ မူရင်းဘာသာစကားအတိုင်း ရှိနေပါမည်။

<!-- /coderabbit-ai-generated:v1 -->

| Panel menu | လုပ်ဆောင်ချက် | ဥပမာ |
| --- | --- | --- |
| Дашборд (Dashboard) | ၂၄ နာရီ audit နဲ့ နောက်ဆုံး paid Stars orders ကိုကြည့်သည် | ငွေဝင်ထားတဲ့ order ကို refresh နှိပ်ပြီး စစ်ပါ။ |
| Аналитика (Analytics) | Orders၊ revenue၊ cost၊ profit၊ provider နဲ့ conversion ကိုကြည့်သည်။ နေ့စဉ်ဂရပ် ၃၀ ရက်ပါသည်။ | Payment provider အလိုက် orders နဲ့ revenue နှိုင်းကြည့်ပါ။ |
| Пользователи (Users) | User ID သို့မဟုတ် username နဲ့ ရှာပြီး orders၊ Stars၊ revenue နဲ့ profit ကိုကြည့်သည် | Search မှာ `123456789` ထည့်ပြီး ရက်အပိုင်းအခြားရွေးပါ။ |
| Промокоды (Promos) | Promo codes ကြည့်ခြင်း၊ အသစ်ဖန်တီးခြင်း၊ တူညီသော code ကို update လုပ်ခြင်း | Code `PROMO10`၊ 10%၊ max uses 100 နဲ့ expiry date ထည့်ပြီး Create နှိပ်ပါ။ |
| Бонусы (Bonuses) | Bonus စာရင်းကြည့်ခြင်း၊ claim link ဖန်တီးခြင်း၊ user IDs အများအပြားကို bonus ပေးခြင်း | Stars = 50၊ TTL = 1440 minutes၊ max uses = 1 နဲ့ claim link ဖန်တီးပါ။ |
| Розыгрыш (Raffle) | Summary၊ participant CSV၊ ranking recalculation နဲ့ period reset | CSV export နဲ့ participant list ကိုကြည့်ပါ။ Reset က period အသစ် စတာဖြစ်လို့ လုပ်မီ စစ်ပါ။ |
| Настройки (Settings) | Stars price tiers၊ referral %၊ report time၊ raffle prize၊ banner နဲ့ promo text ပြင်ခြင်း | Tier 1 ကို 1.39 ထည့်ရင် ပထမ tier ထဲက 100 Stars အတွက် အခြေခံတွက်ချက်မှု 139 RUB ဖြစ်ပါတယ်။ Save နှိပ်မှ သိမ်းပါတယ်။ |

Report time က Moscow time ဖြစ်ပါတယ်။ Panel မှာ gift catalog ကို ပြင်တဲ့ screen မပါသေးပါ။ Backend မှာ authenticated gift catalog API ရှိပါတယ်။

## Customer Mini App မှာ ဘာတွေပါလဲ

- **Shop:** Stars နဲ့ gifts ရွေး၊ ကိုယ်တိုင် သို့မဟုတ် လက်ခံသူရွေးပြီး payment စတင်နိုင်သည်။ Telegram Premium ခလုတ်ကို လက်ရှိ ပိတ်ထားသည်။
- **Payments:** Crypto Pay၊ Platega/SBP/card၊ TON Connect နဲ့ Telegram Stars flows တွေရှိသည်။ သက်ဆိုင်ရာ provider နဲ့ delivery credentials ပြည့်စုံမှ အမှန်တကယ် အသုံးပြုနိုင်သည်။
- **Profile:** account ID၊ purchase history၊ referral link/balance၊ bonus balance နဲ့ promo code ပါသည်။ Support/channel links ကို env ထည့်မှ ပြသည်။
- **Raffle:** period အလိုက် ဝယ်ယူထားသော Stars၊ leaderboard နဲ့ prize အချက်အလက်ကို ကြည့်နိုင်သည်။
- **Bot:** owner/admin က `/info`, `/today`, `/report` သုံးနိုင်သည်။ ဥပမာ `/promo PROMO10 10 100 true 2027-12-31` က promo code တစ်ခု သိမ်းသည်။ `/grant 50 1440 1 promo` က bonus claim link ဖန်တီးသည်။ `/broadcast <message>` က users များဆီ message ပို့သည်။

ခလုတ်မပေါ်ရင် Telegram ထဲမှ app ကို ပြန်ဖွင့်ပြီး Railway ရဲ့ `TG_OWNER_ID` နဲ့ `BOT_TOKEN` ကို စစ်ပါ။ OTP မရရင် owner account နဲ့ bot ကို private chat မှာ `/start` ပို့ထားကြောင်းနဲ့ deploy logs ကို စစ်ပါ။ Customer တွေကို မျှဝေမီ payment မှ delivery အထိ စမ်းသပ် order နဲ့ အရင်စစ်ပါ။

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:3f4cc7ef766ea1d5971cc52836c34e6d8b49504f1a091fc6c32bc22019d74004 -->

Database က MongoDB ဖြစ်ပါတယ်။ Atlas ချိတ်ဖို့ [Railway setup](railway.md) ကိုကြည့်ပါ။

<!-- /coderabbit-ai-generated:v1 -->
