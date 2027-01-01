<!-- coderabbit-ai-generated:v1 -->

# More Stars: Owner အသုံးပြုရန် လမ်းညွှန်

## Owner panel ဘယ်လိုဖွင့်မလဲ

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f4678fb38dcdf1027d29af63dda179d9dedf24f12fe419938eb3b0af93d65069 -->

1. Railway app service ရဲ့ Variables မှာ `BOT_TOKEN`, `MONGODB_URI`, `TG_OWNER_ID` ထည့်ပါ။ `TG_OWNER_ID` က owner ရဲ့ Telegram numeric user ID ဖြစ်ပါတယ်။ [Railway setup](railway.md) ကို ကြည့်ပါ။

<!-- /coderabbit-ai-generated:v1 -->
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:0fcb43a7638269425f3dc84dafb1bbc75d9353dfafd5af4392087e2f72e505ed -->

2. ပိုင်ရှင်အကောင့်နဲ့ bot ရဲ့ Mini App ကို Telegram ထဲမှာ ဖွင့်ပါ။
3. **Profile → Owner panel → Open panel** ကိုနှိပ်ပါ။ Telegram က အတည်ပြုထားတဲ့ ပိုင်ရှင်ဖြစ်ရင် login form နဲ့ OTP မလိုဘဲ panel ဝင်ပါမယ်။
4. Owner session က တစ်နာရီခံပါတယ်။ Telegram အတည်ပြုချက် သက်တမ်းကျော်သွားရင် Mini App ကို ပိတ်ပြီး Telegram ကနေ ပြန်ဖွင့်ပါ။ **Sign out** က လက်ရှိ session ကို ပိတ်ပေးပါတယ်။

Browser ကနေ panel URL ကို တိုက်ရိုက်ဖွင့်သူနဲ့ `ADMIN_CHAT_ID` အောက်က admins တွေက မူလ OTP login ကို သုံးနိုင်ပါတယ်။ Store controls နဲ့ Orders က Telegram မှာ အတည်ပြုထားတဲ့ owner session အတွက်ပဲ ဖြစ်ပါတယ်။ Owner တစ်ယောက်တည်း သုံးမယ်ဆို `ADMIN_CHAT_ID` ကို ဗလာထားပါ။

<!-- /coderabbit-ai-generated:v1 -->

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
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f6af17ef8dc627ca80a70c4950aeeec08a07a7c9d62efdc0737d1c55f2da9ee2 -->

| Настройки (Settings) | Referral %၊ report time၊ raffle prize၊ banner နဲ့ promo text ပြင်ခြင်း | Stars အတွက် Fragment ဈေး + 15% သုံးသဖြင့် tier နှုန်းဟောင်းများသည် Stars checkout ကို မသက်ရောက်ပါ။ Save နှိပ်မှ သိမ်းပါတယ်။ |

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:3e4568dd009cebf0198af76e94a5cc0af28752598047c3811b726b9a7b73cb73 -->

### ဆိုင်ကို ထိန်းချုပ်ရန်

| မီနူး | လုပ်နိုင်တာ |
| --- | --- |
| **Store controls** (owner only) | အော်ဒါအသစ်တွေကို ယာယီရပ်ရန်၊ Stars/လက်ဆောင် ရောင်းချမှုကို သီးခြားပိတ်ရန်၊ CryptoBot၊ Platega၊ TON Wallet နဲ့ လက်ဆောင်အတွက် Telegram Stars ပေးချေမှုတွေကို ရွေးဖွင့်ပိတ်ရန်။ Support နဲ့ channel လင့်ခ်တွေကိုလည်း ပြောင်းနိုင်ပါတယ်။ |
| **Gift catalog** | Gift ID၊ အမည်၊ RUB/Stars စျေး၊ ပုံလင့်ခ်၊ စီမယ့်အစဉ်နဲ့ active status ကို သတ်မှတ်နိုင်ပါတယ်။ အရင်ရှိတဲ့ gift ကို **Edit** နှိပ်ပြီး ပြင်ပါ။ Active ပိတ်ထားရင် ဆိုင်မှာ မပြပါ။ |
| **Orders** (owner only) | Order ID၊ User ID သို့မဟုတ် payment status နဲ့ ရှာပြီး ကိုက်ညီတဲ့ နောက်ဆုံး အော်ဒါ ၅၀ ရဲ့ ပေးချေမှုနဲ့ ပို့ဆောင်မှု အခြေအနေကို ကြည့်နိုင်ပါတယ်။ |

**Save changes** နှိပ်ပြီးမှ store settings အသက်ဝင်ပါမယ်။ Checkout ပိတ်တာက အော်ဒါအသစ်တွေကိုသာ တားပါတယ်။ ရှိပြီးသား ပေးချေမှု၊ webhook နဲ့ ပို့ဆောင်မှုတွေ ဆက်လုပ်ပါမယ်။ Provider credentials၊ bot token နဲ့ MongoDB connection ကို Railway Variables မှာပဲ ပြင်ပါ။

Report time က Moscow time ဖြစ်ပါတယ်။

<!-- /coderabbit-ai-generated:v1 -->

## Customer Mini App မှာ ဘာတွေပါလဲ

- **Shop:** Stars နဲ့ gifts ရွေး၊ ကိုယ်တိုင် သို့မဟုတ် လက်ခံသူရွေးပြီး payment စတင်နိုင်သည်။ Telegram Premium ခလုတ်ကို လက်ရှိ ပိတ်ထားသည်။
- **Payments:** Crypto Pay၊ Platega/SBP/card၊ TON Connect နဲ့ Telegram Stars flows တွေရှိသည်။ သက်ဆိုင်ရာ provider နဲ့ delivery credentials ပြည့်စုံမှ အမှန်တကယ် အသုံးပြုနိုင်သည်။
- **Profile:** account ID၊ purchase history၊ referral link/balance၊ bonus balance နဲ့ promo code ပါသည်။ <!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:249003eb1a7c8fea56f3a6ff268a89cd7e09c62eaab8ab6307f12f72b0ea0524 -->

Support/channel links ကို Store controls သို့မဟုတ် Railway Variables မှာ ထည့်မှ ပြသည်။

<!-- /coderabbit-ai-generated:v1 -->
- **Raffle:** period အလိုက် ဝယ်ယူထားသော Stars၊ leaderboard နဲ့ prize အချက်အလက်ကို ကြည့်နိုင်သည်။
- **Bot:** owner/admin က `/info`, `/today`, `/report` သုံးနိုင်သည်။ ဥပမာ `/promo PROMO10 10 100 true 2027-12-31` က promo code တစ်ခု သိမ်းသည်။ `/grant 50 1440 1 promo` က bonus claim link ဖန်တီးသည်။ `/broadcast <message>` က users များဆီ message ပို့သည်။

ခလုတ်မပေါ်ရင် Telegram ထဲမှ app ကို ပြန်ဖွင့်ပြီး Railway ရဲ့ `TG_OWNER_ID` နဲ့ `BOT_TOKEN` ကို စစ်ပါ။ OTP မရရင် owner account နဲ့ bot ကို private chat မှာ `/start` ပို့ထားကြောင်းနဲ့ deploy logs ကို စစ်ပါ။ Customer တွေကို မျှဝေမီ payment မှ delivery အထိ စမ်းသပ် order နဲ့ အရင်စစ်ပါ။

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:3f4cc7ef766ea1d5971cc52836c34e6d8b49504f1a091fc6c32bc22019d74004 -->

Database က MongoDB ဖြစ်ပါတယ်။ Atlas ချိတ်ဖို့ [Railway setup](railway.md) ကိုကြည့်ပါ။

<!-- /coderabbit-ai-generated:v1 -->
