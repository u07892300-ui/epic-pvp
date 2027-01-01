const adminLanguage = ['en', 'my'].includes(localStorage.getItem('lang')) ? localStorage.getItem('lang') : 'ru';
const adminTranslations = {
  "MMK per 1 TON": {"en":"MMK per 1 TON","my":"1 TON အတွက် MMK နှုန်း","ru":"MMK за 1 TON"},
  "Save TON rate": {"en":"Save TON rate","my":"TON နှုန်း သိမ်းရန်","ru":"Сохранить курс TON"},
  "TON rate saved.": {"en":"TON rate saved.","my":"TON နှုန်း သိမ်းပြီးပါပြီ။","ru":"Курс TON сохранён."},
  "Could not load TON rate.": {"en":"Could not load TON rate.","my":"TON နှုန်း မဖွင့်နိုင်ပါ။ Panel ကို ပြန်ဖွင့်ပါ။","ru":"Не удалось загрузить курс TON."},
  "MMK balances": {"en":"MMK balances","my":"MMK လက်ကျန်များ","ru":"Баланс MMK"},
  "Telegram user ID": {"en":"Telegram user ID","my":"Telegram အသုံးပြုသူ ID","ru":"ID пользователя Telegram"},
  "Find balance": {"en":"Find balance","my":"လက်ကျန် ရှာရန်","ru":"Найти баланс"},
  "Available balance": {"en":"Available balance","my":"သုံးနိုင်သော လက်ကျန်","ru":"Доступный баланс"},
  "Balance adjustment": {"en":"Balance adjustment","my":"လက်ကျန် ပြင်ဆင်မှု","ru":"Корректировка баланса"},
  "Add MMK": {"en":"Add MMK","my":"MMK ထည့်ရန်","ru":"Пополнить MMK"},
  "Deduct MMK": {"en":"Deduct MMK","my":"MMK နှုတ်ရန်","ru":"Списать MMK"},
  "Amount (MMK)": {"en":"Amount (MMK)","my":"ငွေပမာဏ (MMK)","ru":"Сумма (MMK)"},
  "Adjustment reason": {"en":"Adjustment reason","my":"ပြင်ဆင်သည့် အကြောင်းရင်း","ru":"Причина корректировки"},
  "Save adjustment": {"en":"Save adjustment","my":"ပြင်ဆင်မှု သိမ်းရန်","ru":"Сохранить корректировку"},
  "Change (MMK)": {"en":"Change (MMK)","my":"အပြောင်းအလဲ (MMK)","ru":"Изменение (MMK)"},
  "Remaining balance": {"en":"Remaining balance","my":"ကျန်ငွေ","ru":"Остаток средств"},
  "Details": {"en":"Details","my":"အသေးစိတ်","ru":"Подробности"},
  "Awaiting owner wallet funds": {"en":"Awaiting owner wallet funds","my":"Owner wallet ထဲ TON ဖြည့်ရန် စောင့်နေသည်","ru":"Ожидает пополнения кошелька"},
  "Queued": {"en":"Queued","my":"ပို့ဖို့ စောင့်နေသည်","ru":"В очереди"},
  "Checking transfer": {"en":"Checking transfer","my":"ငွေလွှဲမှု စစ်နေသည်","ru":"Проверяем перевод"},
  "Sent": {"en":"Sent","my":"ပို့ပြီး","ru":"Отправлено"},
  "Needs review": {"en":"Needs review","my":"စစ်ဆေးရန်","ru":"Требуется проверка"},
  "Refunded": {"en":"Refunded","my":"ငွေပြန်ထည့်ပြီး","ru":"Возвращено"},
  "Cancel and refund": {"en":"Cancel and refund","my":"ပယ်ဖျက်ပြီး MMK ပြန်ထည့်ရန်","ru":"Отменить и вернуть средства"},
  "Purchase refunded.": {"en":"Purchase refunded.","my":"MMK လက်ကျန်သို့ ပြန်ထည့်ပြီးပါပြီ။","ru":"Средства возвращены."},
  "Insufficient MMK balance.": {"en":"Insufficient MMK balance.","my":"MMK လက်ကျန် မလုံလောက်ပါ။","ru":"Недостаточно средств в MMK."},
  "Admin Access": {
    "en": "Admin Access",
    "my": "စီမံခန့်ခွဲမှု ဝင်ရန်"
  },
  "Admin Login": {
    "en": "Admin Login",
    "my": "စီမံခန့်ခွဲမှု ဝင်ရန်"
  },
  "Request one-time code in Telegram, then enter it here.": {
    "en": "Request one-time code in Telegram, then enter it here.",
    "my": "Telegram မှတစ်ကြိမ်သုံးကုဒ် တောင်းပြီး ဤနေရာတွင် ထည့်ပါ။"
  },
  "Send code": {
    "en": "Send code",
    "my": "ကုဒ်တောင်းရန်"
  },
  "Verify": {
    "en": "Verify",
    "my": "အတည်ပြုရန်"
  },
  "6-digit code": {
    "en": "6-digit code",
    "my": "ဂဏန်း ၆ လုံးကုဒ်"
  },
  "Админка": {
    "en": "Admin",
    "my": "စီမံခန့်ခွဲမှု"
  },
  "Панель администратора": {
    "en": "Admin panel",
    "my": "စီမံခန့်ခွဲမှု"
  },
  "Дашборд": {
    "en": "Dashboard",
    "my": "အကျဉ်းချုပ်"
  },
  "Аналитика": {
    "en": "Analytics",
    "my": "စာရင်းအချက်အလက်"
  },
  "Пользователи": {
    "en": "Users",
    "my": "အသုံးပြုသူများ"
  },
  "Промокоды": {
    "en": "Promo codes",
    "my": "ပရိုမိုကုဒ်များ"
  },
  "Бонусы": {
    "en": "Bonuses",
    "my": "ဘောနပ်စ်များ"
  },
  "Розыгрыш": {
    "en": "Raffle",
    "my": "ကံစမ်းမဲ"
  },
  "Настройки": {
    "en": "Settings",
    "my": "ဆက်တင်များ"
  },
  "Аудит · 24 часа": {
    "en": "Audit · 24 hours",
    "my": "မှတ်တမ်း · ၂၄ နာရီ"
  },
  "Аудит · Последние": {
    "en": "Audit · Recent",
    "my": "မှတ်တမ်း · နောက်ဆုံး"
  },
  "Обновить": {
    "en": "Refresh",
    "my": "ပြန်လည်စစ်ရန်"
  },
  "Загрузка...": {
    "en": "Loading...",
    "my": "ဖွင့်နေသည်..."
  },
  "Последние 200 оплаченных заказов на звёзды.": {
    "en": "Latest 200 paid Stars orders.",
    "my": "နောက်ဆုံး ငွေပေးပြီး Stars order ၂၀၀။"
  },
  "Графики по дням (30 дней)": {
    "en": "Daily charts (30 days)",
    "my": "နေ့စဉ်ဇယား (ရက် ၃၀)"
  },
  "Выручка, ₽": {
    "en": "Revenue, ₽",
    "my": "ဝင်ငွေ၊ ₽"
  },
  "Прибыль, ₽": {
    "en": "Profit, ₽",
    "my": "အမြတ်၊ ₽"
  },
  "Заказы, шт": {
    "en": "Orders",
    "my": "အော်ဒါများ"
  },
  "Открытия": {
    "en": "Opens",
    "my": "ဖွင့်ကြည့်မှု"
  },
  "Период:": {
    "en": "Period:",
    "my": "ကာလ:"
  },
  "Воронка (уник.):": {
    "en": "Funnel (unique):",
    "my": "အသုံးပြုသူအဆင့်များ:"
  },
  "Открыли": {
    "en": "Opened",
    "my": "ဖွင့်ကြည့်"
  },
  "Выбрали": {
    "en": "Selected",
    "my": "ရွေးချယ်"
  },
  "Оплатили": {
    "en": "Paid",
    "my": "ငွေပေးချေ"
  },
  "Выручка": {
    "en": "Revenue",
    "my": "ဝင်ငွေ"
  },
  "Себестоимость": {
    "en": "Cost",
    "my": "ကုန်ကျစရိတ်"
  },
  "Прибыль": {
    "en": "Profit",
    "my": "အမြတ်"
  },
  "Провайдеры": {
    "en": "Providers",
    "my": "ဝန်ဆောင်မှုပေးသူများ"
  },
  "Провайдер": {
    "en": "Provider",
    "my": "ဝန်ဆောင်မှုပေးသူ"
  },
  "Заказы": {
    "en": "Orders",
    "my": "အော်ဒါများ"
  },
  "Выручка ₽": {
    "en": "Revenue ₽",
    "my": "ဝင်ငွေ ₽"
  },
  "Себестоимость ₽": {
    "en": "Cost ₽",
    "my": "ကုန်ကျစရိတ် ₽"
  },
  "Прибыль ₽": {
    "en": "Profit ₽",
    "my": "အမြတ် ₽"
  },
  "Конв. %": {
    "en": "Conversion %",
    "my": "ပြောင်းလဲမှု %"
  },
  "ТОП пользователей (выручка)": {
    "en": "Top users (revenue)",
    "my": "ဝင်ငွေအများဆုံး အသုံးပြုသူများ"
  },
  "Поиск пользователей и прибыль": {
    "en": "User search and profit",
    "my": "အသုံးပြုသူနှင့် အမြတ်ရှာရန်"
  },
  "Поиск (id / @username)": {
    "en": "Search (ID / @username)",
    "my": "ရှာရန် (ID / @username)"
  },
  "Период (дней)": {
    "en": "Period (days)",
    "my": "ကာလ (ရက်)"
  },
  "Искать": {
    "en": "Search",
    "my": "ရှာရန်"
  },
  "Пользователь": {
    "en": "User",
    "my": "အသုံးပြုသူ"
  },
  "Все": {
    "en": "All",
    "my": "အားလုံး"
  },
  "Активные": {
    "en": "Active",
    "my": "အသုံးပြုနိုင်"
  },
  "Истёкшие": {
    "en": "Expired",
    "my": "သက်တမ်းကုန်"
  },
  "Использованы": {
    "en": "Used",
    "my": "သုံးပြီး"
  },
  "Код": {
    "en": "Code",
    "my": "ကုဒ်"
  },
  "Исп.": {
    "en": "Used",
    "my": "သုံးစွဲမှု"
  },
  "Статус": {
    "en": "Status",
    "my": "အခြေအနေ"
  },
  "До": {
    "en": "Until",
    "my": "သက်တမ်း"
  },
  "Создан": {
    "en": "Created",
    "my": "ဖန်တီးသည့်ရက်"
  },
  "Источник": {
    "en": "Source",
    "my": "ရင်းမြစ်"
  },
  "Звёзды": {
    "en": "Stars",
    "my": "Stars"
  },
  "Массовая выдача бонусов": {
    "en": "Bulk bonus grants",
    "my": "ဘောနပ်စ်အစုလိုက်ပေးရန်"
  },
  "User IDs (через запятую/пробел/перенос)": {
    "en": "User IDs (comma, space or new line)",
    "my": "User ID များ (ကော်မာ၊ space သို့မဟုတ် စာကြောင်းခြားပါ)"
  },
  "TTL (мин)": {
    "en": "TTL (minutes)",
    "my": "သက်တမ်း (မိနစ်)"
  },
  "Выдать бонусы": {
    "en": "Grant bonuses",
    "my": "ဘောနပ်စ်ပေးရန်"
  },
  "Управление розыгрышем": {
    "en": "Raffle management",
    "my": "ကံစမ်းမဲ စီမံရန်"
  },
  "Сбросить период": {
    "en": "Reset period",
    "my": "ကာလပြန်စရန်"
  },
  "Пересчитать топ": {
    "en": "Recalculate ranking",
    "my": "အဆင့်ပြန်တွက်ရန်"
  },
  "Сводка": {
    "en": "Summary",
    "my": "အကျဉ်းချုပ်"
  },
  "Экспорт CSV": {
    "en": "Export CSV",
    "my": "CSV ထုတ်ရန်"
  },
  "Сбросить период — начинается новый период с текущего момента.": {
    "en": "Reset period starts a new period now.",
    "my": "ကာလပြန်စလျှင် ယခုအချိန်မှ ကာလအသစ် စပါမည်။"
  },
  "Пересчитать топ — мгновенно обновляет рейтинг участников.": {
    "en": "Recalculate ranking updates participant rankings.",
    "my": "အဆင့်ပြန်တွက်ခြင်းက ပါဝင်သူများ၏ အဆင့်ကို ပြင်ဆင်ပါမည်။"
  },
  "Сводка — кто лидирует и есть ли победитель дня.": {
    "en": "Summary shows leaders and the day's winner.",
    "my": "အကျဉ်းချုပ်တွင် ဦးဆောင်သူနှင့် ယနေ့ကံထူးရှင်ကို ပြပါမည်။"
  },
  "Экспорт CSV — полный список участников с шансами.": {
    "en": "Export CSV downloads the participant list and chances.",
    "my": "CSV တွင် ပါဝင်သူစာရင်းနှင့် အနိုင်ရနိုင်ခြေများ ပါဝင်ပါသည်။"
  },
  "Время отчёта (HH:MM)": {
    "en": "Report time (HH:MM)",
    "my": "အစီရင်ခံချိန် (HH:MM)"
  },
  "Реферальный %": {
    "en": "Referral %",
    "my": "မိတ်ဆက်ဆု %"
  },
  "Цена tier 1 (": {
    "en": "Tier 1 price (",
    "my": "အဆင့် ၁ စျေးနှုန်း ("
  },
  "Цена tier 2 (": {
    "en": "Tier 2 price (",
    "my": "အဆင့် ၂ စျေးနှုန်း ("
  },
  "Цена tier 3 (>5000)": {
    "en": "Tier 3 price (>5000)",
    "my": "အဆင့် ၃ စျေးနှုန်း (>5000)"
  },
  "Приз (заголовок)": {
    "en": "Prize title",
    "my": "ဆုအမည်"
  },
  "Приз (описание)": {
    "en": "Prize description",
    "my": "ဆုဖော်ပြချက်"
  },
  "Ссылка на приз (URL)": {
    "en": "Prize URL",
    "my": "ဆုလင့်ခ် (URL)"
  },
  "Баннер включён (true/false)": {
    "en": "Banner enabled (true/false)",
    "my": "Banner ဖွင့်ရန် (true/false)"
  },
  "Заголовок баннера": {
    "en": "Banner title",
    "my": "Banner ခေါင်းစဉ်"
  },
  "Текст баннера": {
    "en": "Banner text",
    "my": "Banner စာသား"
  },
  "Ссылка баннера": {
    "en": "Banner link",
    "my": "Banner လင့်ခ်"
  },
  "Баннер до (YYYY-MM-DD или ISO)": {
    "en": "Banner expires (YYYY-MM-DD or ISO)",
    "my": "Banner သက်တမ်း (YYYY-MM-DD သို့မဟုတ် ISO)"
  },
  "Текст под промокодом": {
    "en": "Text below promo code",
    "my": "ပရိုမိုကုဒ်အောက် စာသား"
  },
  "Сохранить": {
    "en": "Save",
    "my": "သိမ်းရန်"
  },
  "Создать промокод": {
    "en": "Create promo code",
    "my": "ပရိုမိုကုဒ် ဖန်တီးရန်"
  },
  "Процент": {
    "en": "Percent",
    "my": "ရာခိုင်နှုန်း"
  },
  "Лимит использований": {
    "en": "Usage limit",
    "my": "အသုံးပြုခွင့်အရေအတွက်"
  },
  "Истекает (YYYY-MM-DD)": {
    "en": "Expires (YYYY-MM-DD)",
    "my": "သက်တမ်းကုန်ရက် (YYYY-MM-DD)"
  },
  "Создать": {
    "en": "Create",
    "my": "ဖန်တီးရန်"
  },
  "Создать бонус-ссылку": {
    "en": "Create bonus link",
    "my": "ဘောနပ်စ်လင့်ခ် ဖန်တီးရန်"
  },
  "Создать ссылку": {
    "en": "Create link",
    "my": "လင့်ခ်ဖန်တီးရန်"
  },
  "Нет данных": {
    "en": "No data",
    "my": "အချက်အလက်မရှိပါ"
  },
  "Не удалось": {
    "en": "Failed",
    "my": "မအောင်မြင်ပါ"
  },
  "Ошибка": {
    "en": "Error",
    "my": "အမှား"
  },
  "Сохранено": {
    "en": "Saved",
    "my": "သိမ်းပြီးပါပြီ"
  },
  "Ошибка сохранения": {
    "en": "Could not save",
    "my": "သိမ်း၍မရပါ"
  },
  "Период сброшен": {
    "en": "Period reset",
    "my": "ကာလအသစ် စပြီးပါပြီ"
  },
  "Сброс не удался": {
    "en": "Reset failed",
    "my": "ပြန်စ၍မရပါ"
  },
  "Сводка не получена": {
    "en": "Could not load summary",
    "my": "အကျဉ်းချုပ် ရယူ၍မရပါ"
  },
  "Code sent": {
    "en": "Code sent",
    "my": "ကုဒ်ပို့ပြီးပါပြီ"
  },
  "Failed to send": {
    "en": "Failed to send",
    "my": "ကုဒ်ပို့၍မရပါ"
  },
  "Invalid code": {
    "en": "Invalid code",
    "my": "ကုဒ်မမှန်ပါ"
  },
  "Выборы": {
    "en": "Selections",
    "my": "ရွေးချယ်မှုများ"
  },
  "Создано": {
    "en": "Created",
    "my": "ဖန်တီးပြီး"
  },
  "Оплачено": {
    "en": "Paid",
    "my": "ငွေပေးပြီး"
  },
  "Неудачи": {
    "en": "Failed",
    "my": "မအောင်မြင်"
  },
  "Средний чек": {
    "en": "Average order",
    "my": "ပျမ်းမျှအော်ဒါ"
  },
  "уник.": {
    "en": "unique",
    "my": "မတူညီသူ"
  },
  "активен": {
    "en": "Active",
    "my": "အသုံးပြုနိုင်"
  },
  "истёк": {
    "en": "Expired",
    "my": "သက်တမ်းကုန်"
  },
  "исчерпан": {
    "en": "Used",
    "my": "သုံးပြီး"
  },
  "выключен": {
    "en": "Disabled",
    "my": "ပိတ်ထားသည်"
  },
  "Пересчёт не удался": {
    "en": "Recalculation failed",
    "my": "ပြန်တွက်၍မရပါ"
  },
  "Пересчёт OK": {
    "en": "Recalculated",
    "my": "ပြန်တွက်ပြီး"
  },
  "победитель": {
    "en": "Winner",
    "my": "ကံထူးရှင်"
  },
  "участников": {
    "en": "Participants",
    "my": "ပါဝင်သူ"
  },
  "звёзд": {
    "en": "Stars",
    "my": "Stars"
  },
  "Ссылка": {
    "en": "Link",
    "my": "လင့်ခ်"
  },
  "Курс для себестоимости": {
    "en": "Cost exchange rate",
    "my": "ကုန်ကျစရိတ် ငွေလဲနှုန်း"
  },
  "Акция недели": {
    "en": "Weekly promotion",
    "my": "ယခုအပတ် ပရိုမိုးရှင်း"
  },
  "NFT-подарок или бонусные звёзды": {
    "en": "NFT gift or bonus Stars",
    "my": "NFT လက်ဆောင် သို့မဟုတ် ဘောနပ်စ် Stars"
  },
  "Победитель получит приз после розыгрыша.": {
    "en": "The winner receives the prize after the draw.",
    "my": "မဲဖောက်ပြီးနောက် ကံထူးရှင်က ဆုရရှိပါမည်။"
  },
  "Скидка 5% на звёзды": {
    "en": "5% off Stars",
    "my": "Stars ကို ၅% လျှော့စျေး"
  },
  "Скидки и промокоды в нашем канале": {
    "en": "Discounts and promo codes in our channel",
    "my": "လျှော့စျေးနှင့် ပရိုမိုကုဒ်များကို ချန်နယ်တွင် ကြည့်ပါ။"
  },
  "683310989 или @username": {
    "en": "683310989 or @username",
    "my": "683310989 သို့မဟုတ် @username"
  },
  "Цена tier 1 (<=1000)": {
    "en": "Tier 1 price (≤1000)",
    "my": "အဆင့် ၁ စျေးနှုန်း (≤1000)"
  },
  "Stars prices use Fragment plus 15%; the legacy tier rates below do not affect Stars checkout.": {
    "en": "Stars prices use Fragment plus 15%; the legacy tier rates below do not affect Stars checkout.",
    "my": "Stars ဈေးကို Fragment ဈေးတွင် ၁၅% ပေါင်းတွက်သည်။ အောက်ပါ tier နှုန်းဟောင်းများသည် Stars ဝယ်ယူမှုကို မသက်ရောက်ပါ။",
    "ru": "Цена звёзд рассчитывается по Fragment с наценкой 15%; старые тарифы ниже не влияют на покупку звёзд."
  },
  "Цена tier 2 (<=5000)": {
    "en": "Tier 2 price (≤5000)",
    "my": "အဆင့် ၂ စျေးနှုန်း (≤5000)"
  },
  "Store controls": {
    "en": "Store controls",
    "my": "ဆိုင် ထိန်းချုပ်ရန်",
    "ru": "Управление магазином"
  },
  "Orders": {
    "en": "Orders",
    "my": "အော်ဒါများ",
    "ru": "Заказы"
  },
  "Gift catalog": {
    "en": "Gift catalog",
    "my": "လက်ဆောင်စာရင်း",
    "ru": "Каталог подарков"
  },
  "Sign out": {
    "en": "Sign out",
    "my": "အကောင့်မှ ထွက်ရန်",
    "ru": "Выйти"
  },
  "Pausing checkout stops new orders. Existing payments and deliveries continue.": {
    "en": "Pausing checkout stops new orders. Existing payments and deliveries continue.",
    "my": "အော်ဒါအသစ်များကိုသာ ရပ်ပါမည်။ ရှိပြီးသား ငွေပေးချေမှုနှင့် ပို့ဆောင်မှုများ ဆက်လုပ်ပါမည်။",
    "ru": "Приостановка блокирует новые заказы; существующие оплаты и доставки продолжаются."
  },
  "Accept new orders": {
    "en": "Accept new orders",
    "my": "အော်ဒါအသစ် လက်ခံရန်",
    "ru": "Принимать новые заказы"
  },
  "Sell Stars": {
    "en": "Sell Stars",
    "my": "Stars ရောင်းရန်",
    "ru": "Продавать звёзды"
  },
  "Sell gifts": {
    "en": "Sell gifts",
    "my": "လက်ဆောင် ရောင်းရန်",
    "ru": "Продавать подарки"
  },
  "CryptoBot payments": {
    "en": "CryptoBot payments",
    "my": "CryptoBot ငွေပေးချေမှု",
    "ru": "Оплата через CryptoBot"
  },
  "Platega (SBP and card)": {
    "en": "Platega (SBP and card)",
    "my": "Platega (SBP နှင့် ကတ်)",
    "ru": "Platega (СБП и карта)"
  },
  "TON Wallet payments": {
    "en": "TON Wallet payments",
    "my": "TON Wallet ငွေပေးချေမှု",
    "ru": "Оплата через TON Wallet"
  },
  "Telegram Stars payments for gifts": {
    "en": "Telegram Stars payments for gifts",
    "my": "လက်ဆောင်အတွက် Telegram Stars ပေးချေမှု",
    "ru": "Оплата подарков звёздами"
  },
  "Support link": {
    "en": "Support link",
    "my": "အကူအညီ လင့်ခ်",
    "ru": "Ссылка поддержки"
  },
  "Channel link": {
    "en": "Channel link",
    "my": "ချန်နယ် လင့်ခ်",
    "ru": "Ссылка канала"
  },
  "Save changes": {
    "en": "Save changes",
    "my": "ပြောင်းလဲချက် သိမ်းရန်",
    "ru": "Сохранить изменения"
  },
  "Review payment and delivery status for the latest 50 matching orders.": {
    "en": "Review payment and delivery status for the latest 50 matching orders.",
    "my": "ရှာဖွေမှုနဲ့ ကိုက်ညီတဲ့ နောက်ဆုံးအော်ဒါ ၅၀ ရဲ့ ပေးချေမှုနဲ့ ပို့ဆောင်မှုကို ကြည့်ရန်။",
    "ru": "Оплата и доставка последних 50 подходящих заказов."
  },
  "Order ID": {
    "en": "Order ID",
    "my": "အော်ဒါ ID",
    "ru": "Номер заказа"
  },
  "User ID": {
    "en": "User ID",
    "my": "အသုံးပြုသူ ID",
    "ru": "ID пользователя"
  },
  "Payment status": {
    "en": "Payment status",
    "my": "ငွေပေးချေမှု အခြေအနေ",
    "ru": "Статус оплаты"
  },
  "Delivery status": {
    "en": "Delivery status",
    "my": "ပို့ဆောင်မှု အခြေအနေ",
    "ru": "Статус доставки"
  },
  "All": {
    "en": "All",
    "my": "အားလုံး",
    "ru": "Все"
  },
  "Pending": {
    "en": "Pending",
    "my": "စောင့်ဆိုင်းနေသည်",
    "ru": "Ожидается"
  },
  "Paid": {
    "en": "Paid",
    "my": "ပေးချေပြီး",
    "ru": "Оплачено"
  },
  "Failed": {
    "en": "Failed",
    "my": "မအောင်မြင်ပါ",
    "ru": "Не удалось"
  },
  "Search": {
    "en": "Search",
    "my": "ရှာရန်",
    "ru": "Поиск"
  },
  "Product": {
    "en": "Product",
    "my": "ကုန်ပစ္စည်း",
    "ru": "Товар"
  },
  "Amount (RUB)": {
    "en": "Amount (RUB)",
    "my": "ပမာဏ (RUB)",
    "ru": "Сумма (RUB)"
  },
  "Provider": {
    "en": "Provider",
    "my": "ပေးချေမှု ဝန်ဆောင်မှု",
    "ru": "Провайдер"
  },
  "Created at": {
    "en": "Created at",
    "my": "ဖန်တီးချိန်",
    "ru": "Время создания"
  },
  "Status": {
    "en": "Status",
    "my": "အခြေအနေ",
    "ru": "Статус"
  },
  "Select a gift to edit it or fill in a new gift ID. Turn off Active to hide a gift.": {
    "en": "Select a gift to edit it or fill in a new gift ID. Turn off Active to hide a gift.",
    "my": "ပြင်မယ့် လက်ဆောင်ကို ရွေးပါ သို့မဟုတ် ID အသစ်ထည့်ပါ။ ဖျောက်ရန် ‘ဖွင့်ထားသည်’ ကို ပိတ်ပါ။",
    "ru": "Выберите подарок для правки или введите новый ID; снимите отметку, чтобы скрыть."
  },
  "Gift ID": {
    "en": "Gift ID",
    "my": "လက်ဆောင် ID",
    "ru": "ID подарка"
  },
  "Gift name": {
    "en": "Gift name",
    "my": "လက်ဆောင်အမည်",
    "ru": "Название подарка"
  },
  "Price (RUB)": {
    "en": "Price (RUB)",
    "my": "စျေးနှုန်း (RUB)",
    "ru": "Цена (RUB)"
  },
  "Price (Stars)": {
    "en": "Price (Stars)",
    "my": "စျေးနှုန်း (Stars)",
    "ru": "Цена (звёзды)"
  },
  "Image link": {
    "en": "Image link",
    "my": "ပုံ လင့်ခ်",
    "ru": "Ссылка на изображение"
  },
  "Sort order": {
    "en": "Sort order",
    "my": "စီမည့် အစဉ်",
    "ru": "Порядок"
  },
  "Active": {
    "en": "Active",
    "my": "ဖွင့်ထားသည်",
    "ru": "Активен"
  },
  "Inactive": {
    "en": "Inactive",
    "my": "ပိတ်ထားသည်",
    "ru": "Неактивен"
  },
  "Save gift": {
    "en": "Save gift",
    "my": "လက်ဆောင် သိမ်းရန်",
    "ru": "Сохранить подарок"
  },
  "New gift": {
    "en": "New gift",
    "my": "လက်ဆောင်အသစ်",
    "ru": "Новый подарок"
  },
  "Edit": {
    "en": "Edit",
    "my": "ပြင်ရန်",
    "ru": "Изменить"
  },
  "Loading...": {
    "en": "Loading...",
    "my": "ဖွင့်နေသည်...",
    "ru": "Загрузка..."
  },
  "Changes saved.": {
    "en": "Changes saved.",
    "my": "ပြောင်းလဲချက် သိမ်းပြီးပါပြီ။",
    "ru": "Изменения сохранены."
  },
  "No results": {
    "en": "No results",
    "my": "ရလဒ်မရှိပါ။",
    "ru": "Нет результатов"
  },
  "Open the Mini App as the owner again.": {
    "en": "Open the Mini App as the owner again.",
    "my": "ပိုင်ရှင်အကောင့်နဲ့ Mini App ကို ပြန်ဖွင့်ပါ။",
    "ru": "Снова откройте мини-приложение как владелец."
  },
  "Could not complete this action.": {
    "en": "Could not complete this action.",
    "my": "လုပ်ဆောင်မှု မပြီးမြောက်ပါ။",
    "ru": "Не удалось выполнить действие."
  },
  "pending": {
    "en": "Pending",
    "my": "စောင့်ဆိုင်းနေသည်",
    "ru": "Ожидается"
  },
  "paid": {
    "en": "Paid",
    "my": "ပေးချေပြီး",
    "ru": "Оплачено"
  },
  "failed": {
    "en": "Failed",
    "my": "မအောင်မြင်",
    "ru": "Не удалось"
  },
  "success": {
    "en": "Delivered",
    "my": "ပို့ဆောင်ပြီး",
    "ru": "Доставлено"
  },
  "retry": {
    "en": "Retrying",
    "my": "ထပ်ကြိုးစားနေသည်",
    "ru": "Повтор"
  },
  "peer_invalid": {
    "en": "Recipient unavailable",
    "my": "လက်ခံသူထံ မပို့နိုင်ပါ",
    "ru": "Получатель недоступен"
  },
  "stars": {
    "en": "Stars",
    "my": "Stars",
    "ru": "Звёзды"
  },
  "gift": {
    "en": "Gift",
    "my": "လက်ဆောင်",
    "ru": "Подарок"
  },
  "premium": {
    "en": "Premium",
    "my": "Premium",
    "ru": "Premium"
  },
  "Payments require provider and delivery credentials configured in Railway.": {
    "en": "Payments require provider and delivery credentials configured in Railway.",
    "ru": "Для оплаты требуются настройки платёжного провайдера и доставки в Railway.",
    "my": "ငွေပေးချေရန် Railway မှာ payment နဲ့ ပို့ဆောင်မှု အချက်အလက်တွေ ဖြည့်ရန် လိုပါသည်။"
  }
};
function adminText(text) {
  return adminTranslations[text]?.[adminLanguage] || text;
}
document.documentElement.lang = adminLanguage;
const adminWalker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
while (adminWalker.nextNode()) {
  const node = adminWalker.currentNode;
  if (['SCRIPT', 'STYLE'].includes(node.parentElement?.tagName)) continue;
  const text = node.nodeValue.trim();
  const translated = adminText(text);
  if (text && translated !== text) node.nodeValue = node.nodeValue.replace(text, translated);
}
document.querySelectorAll('[placeholder]').forEach(element => {
  element.placeholder = adminText(element.placeholder);
});
