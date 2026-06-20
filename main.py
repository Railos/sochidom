"""
СочиДом — Посуточная аренда квартир в Сочи
FastAPI backend
"""

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.exception_handlers import http_exception_handler
from typing import Optional
from datetime import datetime
import uvicorn

# ─── APP ────────────────────────────────────────────────────
app = FastAPI(title="СочиДом", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# ─── CUSTOM TEMPLATE FILTERS ────────────────────────────────
def fmt_price(value: int) -> str:
    """Format integer as Russian price: 3500 → '3 500'"""
    return f"{int(value):,}".replace(",", "\u00a0")

templates.env.filters["price"] = fmt_price

# ─── DATA ───────────────────────────────────────────────────
APARTMENTS = [
    {
        "id": 1,
        "title": "Студия «Морской бриз»",
        "location": "ул. Навагинская, Центральный",
        "district": "Центральный",
        "type": "studio",
        "guests": 2,
        "price": 3500,
        "price_old": None,
        "area": 34,
        "floor": "5/9",
        "amenities": ["WiFi", "Кондиционер", "Кухня", "Балкон"],
        "rating": 4.9,
        "reviews_count": 186,
        "image": "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=800&q=80",
        "badge": "Хит",
        "badge_type": "hot",
    },
    {
        "id": 2,
        "title": "1-комн. «Лазурная»",
        "location": "ул. Черноморская, Адлер",
        "district": "Адлер",
        "type": "1room",
        "guests": 3,
        "price": 4500,
        "price_old": 5500,
        "area": 48,
        "floor": "3/5",
        "amenities": ["WiFi", "Кондиционер", "Кухня", "Детская кроватка"],
        "rating": 4.8,
        "reviews_count": 124,
        "image": "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=800&q=80",
        "badge": "Скидка 18%",
        "badge_type": "sale",
    },
    {
        "id": 3,
        "title": "2-комн. «Горный воздух»",
        "location": "ул. Альпийская, Красная Поляна",
        "district": "Красная Поляна",
        "type": "2room",
        "guests": 4,
        "price": 6800,
        "price_old": None,
        "area": 64,
        "floor": "2/4",
        "amenities": ["WiFi", "Камин", "Горная панорама", "Джакузи"],
        "rating": 5.0,
        "reviews_count": 67,
        "image": "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?w=800&q=80",
        "badge": "Топ",
        "badge_type": "top",
    },
    {
        "id": 4,
        "title": "Студия у набережной",
        "location": "ул. Приморская, Хоста",
        "district": "Хоста",
        "type": "studio",
        "guests": 2,
        "price": 3200,
        "price_old": None,
        "area": 28,
        "floor": "1/3",
        "amenities": ["WiFi", "Кондиционер", "Кухня", "Выход к морю"],
        "rating": 4.7,
        "reviews_count": 89,
        "image": "https://images.unsplash.com/photo-1512917774080-9991f1c4c750?w=800&q=80",
        "badge": None,
        "badge_type": None,
    },
    {
        "id": 5,
        "title": "1-комн. «Олимпийская»",
        "location": "Олимпийский пр-т, Адлер",
        "district": "Адлер",
        "type": "1room",
        "guests": 3,
        "price": 4900,
        "price_old": None,
        "area": 52,
        "floor": "7/14",
        "amenities": ["WiFi", "Кондиционер", "Вид на стадион", "ТВ 4K"],
        "rating": 4.8,
        "reviews_count": 211,
        "image": "https://images.unsplash.com/photo-1493809842364-78817add7ffb?w=800&q=80",
        "badge": "Новинка",
        "badge_type": "new",
    },
    {
        "id": 6,
        "title": "3-комн. «Семейная»",
        "location": "ул. Дагомысская, Дагомыс",
        "district": "Дагомыс",
        "type": "3room",
        "guests": 6,
        "price": 8500,
        "price_old": 10000,
        "area": 85,
        "floor": "4/9",
        "amenities": ["WiFi", "Кондиционер", "2 санузла", "Стиральная машина"],
        "rating": 4.9,
        "reviews_count": 43,
        "image": "https://images.unsplash.com/photo-1556020685-ae41abfc9365?w=800&q=80",
        "badge": "Скидка 15%",
        "badge_type": "sale",
    },
]

APARTMENT_DETAILS = {
    1: {
        "slug": "morskoy-briz",
        "description": "Светлая студия в центре Сочи для пары или одного гостя. Квартира находится рядом с Навагинской улицей: удобно дойти до кафе, магазинов, прогулочных зон и пляжа. Внутри есть полноценная кухня, рабочее место, быстрый WiFi и балкон для утреннего кофе.",
        "photos": [
            "/static/img/apartments/flat-1-1.jpg",
            "/static/img/apartments/flat-1-2.jpg",
            "/static/img/apartments/flat-1-3.jpg",
        ],
    },
    2: {
        "slug": "lazurnaya-adler",
        "description": "Однокомнатная квартира в Адлере рядом с морем и городской инфраструктурой. Подходит для пары с ребенком или небольшой компании: отдельная спальня, кухня, кондиционер и детская кроватка по запросу. Хороший вариант для отдыха без машины.",
        "photos": [
            "/static/img/apartments/flat-2-1.jpg",
            "/static/img/apartments/flat-2-2.jpg",
            "/static/img/apartments/flat-2-3.jpg",
        ],
    },
    3: {
        "slug": "gorny-vozduh",
        "description": "Просторные двухкомнатные апартаменты в Красной Поляне с видом на горы. В квартире есть каминная зона, джакузи и большая гостиная для спокойного отдыха после прогулок или катания. Хорошо подходит для семьи или компании до четырех гостей.",
        "photos": [
            "/static/img/apartments/flat-3-1.jpg",
            "/static/img/apartments/flat-3-2.jpg",
            "/static/img/apartments/flat-3-3.jpg",
        ],
    },
    4: {
        "slug": "studiya-u-naberezhnoy",
        "description": "Компактная студия в Хосте рядом с набережной. Вариант для тех, кому важны прогулки у моря, тихий район и быстрый доступ к пляжу. В квартире есть кухня, кондиционер, WiFi и все базовое для короткой поездки.",
        "photos": [
            "/static/img/apartments/flat-4-1.jpg",
            "/static/img/apartments/flat-4-2.jpg",
            "/static/img/apartments/flat-4-3.jpg",
        ],
    },
    5: {
        "slug": "olimpiyskaya-adler",
        "description": "Однокомнатная квартира в Адлере рядом с Олимпийским парком. Из окон открывается вид на стадион, а до главных прогулочных маршрутов района удобно добираться пешком или на такси. Внутри есть кондиционер, кухня, 4K TV и рабочая зона.",
        "photos": [
            "/static/img/apartments/flat-5-1.jpg",
            "/static/img/apartments/flat-5-2.jpg",
            "/static/img/apartments/flat-5-3.jpg",
        ],
    },
    6: {
        "slug": "semeynaya-dagomys",
        "description": "Большая трехкомнатная квартира в Дагомысе для семьи или компании до шести гостей. Планировка подходит для длительного проживания: несколько спальных зон, два санузла, стиральная машина и полноценная кухня. Район спокойный, с удобным выездом к пляжам.",
        "photos": [
            "/static/img/apartments/flat-6-1.jpg",
            "/static/img/apartments/flat-6-2.jpg",
            "/static/img/apartments/flat-6-3.jpg",
        ],
    },
}

for apartment in APARTMENTS:
    apartment.update(APARTMENT_DETAILS[apartment["id"]])
    apartment["image"] = apartment["photos"][0]

APARTMENTS_BY_SLUG = {apartment["slug"]: apartment for apartment in APARTMENTS}
DEAL = APARTMENTS[2]  # Featured deal (индекс можно менять)

REVIEWS = [
    {
        "name": "Алексей П.",
        "date": "Май 2025",
        "rating": 5,
        "text": "Потрясающая квартира с видом на море! Всё чисто, новый ремонт, отличная кровать. Менеджеры всегда на связи, отвечают моментально. Приедем снова!",
        "avatar": "А",
        "source": "Авито",
        "apartment": "Студия «Морской бриз»",
    },
    {
        "name": "Мария К.",
        "date": "Апрель 2025",
        "rating": 5,
        "text": "Брали квартиру на семью с двумя детьми. Всё необходимое есть: рядом пляж, магазины, детская кроватка. Оформление онлайн — быстро и удобно!",
        "avatar": "М",
        "source": "Яндекс Карты",
        "apartment": "1-комн. «Лазурная»",
    },
    {
        "name": "Дмитрий В.",
        "date": "Март 2025",
        "rating": 5,
        "text": "Отдыхали в «Горном воздухе» — невероятные виды! Камин, джакузи, свежий воздух. Это лучший отдых за последние годы. Обязательно вернёмся!",
        "avatar": "Д",
        "source": "2ГИС",
        "apartment": "2-комн. «Горный воздух»",
    },
    {
        "name": "Светлана Р.",
        "date": "Июнь 2025",
        "rating": 5,
        "text": "Прилетели в Сочи впервые. Очень понравилось, что помогли с выбором по телефону. Чистота — на уровне хорошего отеля, но значительно дешевле!",
        "avatar": "С",
        "source": "Суточно.ру",
        "apartment": "1-комн. «Олимпийская»",
    },
]

RULES = [
    {"icon": "🛎️", "title": "Заезд / выезд",       "text": "Заезд с 14:00, выезд до 12:00. Ранний заезд и поздний выезд — по договорённости."},
    {"icon": "📱", "title": "Регистрация онлайн",   "text": "Оформление без бумаг через приложение. Быстро, безопасно, удобно."},
    {"icon": "🔇", "title": "Без вечеринок",        "text": "После 22:00 соблюдаем тишину. Нарушение — выселение и штраф."},
    {"icon": "🚭", "title": "Не курим",             "text": "Курение запрещено во всей квартире и на балконе. Штраф 5 000 ₽."},
    {"icon": "🙏", "title": "Бережное отношение",   "text": "Просим аккуратно обращаться с мебелью и техникой."},
    {"icon": "🐾", "title": "Животные",             "text": "Возможно по предварительному согласованию. Уточняйте при бронировании."},
    {"icon": "🕯️", "title": "Без открытого огня",  "text": "Свечи, бенгальские огни и открытый огонь категорически запрещены."},
    {"icon": "✋", "title": "Без перестановок",     "text": "Расстановка мебели продумана — просим ничего не переставлять."},
    {"icon": "❤️", "title": "Вежливое общение",    "text": "Ожидаем уважительного общения от всех гостей."},
]

FAQ = [
    {"q": "Как происходит бронирование?",
     "a": "Выберите квартиру и даты, оставьте заявку. Менеджер свяжется в течение 15 минут, подтвердит бронирование и пришлёт ссылку для оплаты."},
    {"q": "Нужен ли залог?",
     "a": "Залог 3 000–5 000 ₽ холдируется при заезде и возвращается при выезде, если нет повреждений. В ряде апартаментов залог не взимается при верификации."},
    {"q": "Можно ли заехать раньше 14:00?",
     "a": "Ранний заезд возможен при наличии свободного времени подготовки. Уточняйте у менеджера накануне. Услуга бесплатная."},
    {"q": "Как получить ключи?",
     "a": "В большинстве апартаментов установлены электронные замки. Код приходит в приложение после оплаты — заселяйтесь в любое время."},
    {"q": "Можно ли с детьми?",
     "a": "Конечно! Многие апартаменты оснащены детской кроваткой. Уточняйте при бронировании — подберём подходящий вариант."},
    {"q": "Как отменить бронирование?",
     "a": "Отмена за 48 часов — полный возврат. При отмене менее чем за 48 часов удерживается стоимость первых суток."},
    {"q": "Есть ли бесплатная парковка?",
     "a": "Часть апартаментов оснащена бесплатной парковкой. Информация указана в карточке каждого объекта."},
    {"q": "По какому графику работают менеджеры?",
     "a": "Ежедневно с 08:00 до 23:00. Для проживающих гостей в экстренных ситуациях — круглосуточно."},
]

EXCURSIONS = [
    {"title": "Роза Хутор",          "desc": "Горнолыжный курорт мирового уровня. Летом — хайкинг и канатные дороги с панорамными видами.", "duration": "Целый день", "price": "от 1 500 ₽", "emoji": "⛷️"},
    {"title": "Олимпийский парк",    "desc": "Стадион Фишт, ледовые арены, ночное шоу фонтанов — наследие Олимпиады 2014.",                 "duration": "3–4 часа",   "price": "Бесплатно",   "emoji": "🏟️"},
    {"title": "Дендрарий",           "desc": "Один из лучших ботанических садов России с редкими растениями и канатной дорогой.",           "duration": "2–3 часа",   "price": "от 500 ₽",    "emoji": "🌿"},
    {"title": "Горная Россия",       "desc": "Этнопарк с кавказской кухней, канатными дорогами и захватывающими горными видами.",            "duration": "Полдня",      "price": "от 800 ₽",    "emoji": "🏔️"},
    {"title": "Агурские водопады",   "desc": "Живописный пешеходный маршрут к трём каскадам водопадов в ущелье реки Агура.",                "duration": "3–4 часа",   "price": "от 600 ₽",    "emoji": "💧"},
    {"title": "Сочинский Нацпарк",  "desc": "Треккинг, каньоны, реки и нетронутая природа Западного Кавказа.",                             "duration": "Целый день", "price": "от 1 200 ₽",  "emoji": "🌲"},
]

DISTRICTS = [
    {"name": "Центральный",   "desc": "Сердце Сочи: набережная, рестораны, торговые центры. 5 минут до пляжа пешком.",          "apts": 12, "price": "от 3 500 ₽"},
    {"name": "Адлер",         "desc": "Рядом аэропорт и Олимпийский парк. Тихий район с хорошей инфраструктурой.",               "apts": 18, "price": "от 3 200 ₽"},
    {"name": "Хоста",         "desc": "Уютный зелёный район. Знаменитая Тисо-самшитовая роща в пешей доступности.",             "apts": 7,  "price": "от 2 800 ₽"},
    {"name": "Красная Поляна","desc": "Горный курорт. Роза Хутор, Газпром, Горки Город — лыжи зимой и хайкинг летом.",         "apts": 9,  "price": "от 5 500 ₽"},
    {"name": "Дагомыс",       "desc": "Спокойный семейный район с чистыми пляжами и знаменитой чайной плантацией.",              "apts": 5,  "price": "от 2 900 ₽"},
]

# ─── ROUTES ─────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    deal_price_disc = int(DEAL["price"] * 0.85)
    return templates.TemplateResponse("index.html", {
        "request":          request,
        "apartments":       APARTMENTS,
        "deal":             DEAL,
        "deal_price_disc":  deal_price_disc,
        "reviews":          REVIEWS,
        "rules":            RULES,
        "faq":              FAQ,
        "excursions":       EXCURSIONS,
        "districts":        DISTRICTS,
        "year":             datetime.now().year,
    })


@app.get("/flats/{slug}", response_class=HTMLResponse)
async def flat_detail(request: Request, slug: str):
    apartment = APARTMENTS_BY_SLUG.get(slug)
    if not apartment:
        raise HTTPException(status_code=404)

    similar_apartments = [
        item for item in APARTMENTS
        if item["id"] != apartment["id"]
        and (item["district"] == apartment["district"] or item["type"] == apartment["type"])
    ][:3]

    return templates.TemplateResponse("flat.html", {
        "request": request,
        "apartment": apartment,
        "similar_apartments": similar_apartments,
        "year": datetime.now().year,
    })


@app.post("/booking")
async def submit_booking(
    name:     str           = Form(...),
    phone:    str           = Form(...),
    checkin:  Optional[str] = Form(None),
    checkout: Optional[str] = Form(None),
    guests:   int           = Form(1),
    rooms:    Optional[str] = Form(None),
    district: Optional[str] = Form(None),
    budget:   Optional[str] = Form(None),
    comment:  Optional[str] = Form(None),
    messenger:Optional[str] = Form(None),
):
    """
    Приём заявки на бронирование.
    В продакшене: отправка в Telegram-бот / CRM / email.
    """
    payload = {
        "name": name, "phone": phone,
        "checkin": checkin, "checkout": checkout,
        "guests": guests, "rooms": rooms,
        "district": district, "budget": budget,
        "comment": comment, "messenger": messenger,
        "created_at": datetime.now().isoformat(),
    }
    # TODO: await send_to_telegram(payload)
    # TODO: await send_email(payload)
    print("📩 Новая заявка:", payload)
    return JSONResponse({
        "status": "ok",
        "message": "Заявка принята! Перезвоним в течение 15 минут."
    })


@app.post("/contact")
async def submit_contact(
    name:    str           = Form(...),
    phone:   str           = Form(...),
    message: Optional[str] = Form(None),
):
    print("📬 Сообщение:", name, phone, message)
    return JSONResponse({"status": "ok", "message": "Сообщение отправлено!"})


@app.get("/robots.txt")
async def robots():
    return FileResponse("robots.txt", media_type="text/plain")


@app.get("/sitemap.xml")
async def sitemap():
    return FileResponse("sitemap.xml", media_type="application/xml")


@app.get("/health")
async def health():
    return {"status": "ok", "time": datetime.now().isoformat()}


# ─── 404 HANDLER ────────────────────────────────────────────
@app.exception_handler(404)
async def not_found(request: Request, exc: HTTPException):
    return templates.TemplateResponse(
        "404.html", {"request": request}, status_code=404
    )


# ─── ENTRY POINT ────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
