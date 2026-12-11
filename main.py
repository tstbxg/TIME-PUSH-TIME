import requests
import json
from datetime import datetime, date

# 读取配置
with open("config.json", "r", encoding="utf-8") as f:
    cfg = json.load(f)
APP_ID = cfg["app_id"]
APP_SECRET = cfg["app_secret"]
TEMPLATE_ID = cfg["template_id"]
USER_LIST = cfg["user"]
CITY = cfg["city"]
LOVE_START = cfg["love_start"]
BIRTHDAY1 = cfg["birthday1"]
BIRTHDAY2 = cfg["birthday2"]
BIRTHDAY3 = cfg.get("birthday3", "")
ASTRO = cfg.get("astro", "aries")

SWITCH_CAIHONGPI = cfg.get("Whether_caihongpi", True)
SWITCH_LIZHI = cfg.get("Whether_lizhi", True)
SWITCH_EN = cfg.get("Whether_en", True)
SWITCH_TIP = cfg.get("Whether_tip", True)
SWITCH_HEALTH = cfg.get("Whether_health", True)
SWITCH_LUCKY = cfg.get("Whether_lucky", True)
SWITCH_STAR = cfg.get("Whether_star", True)


def get_access_token():
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={APP_ID}&secret={APP_SECRET}"
    res = requests.get(url, timeout=10)
    return res.json().get("access_token")


weather_code_map = {
    0: "晴天",
    1: "晴",
    2: "少云",
    3: "阴天",
    45: "雾",
    48: "雾凇",
    51: "毛毛雨",
    53: "毛毛雨",
    55: "毛毛雨",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    80: "阵雨",
    81: "阵雨",
    82: "强阵雨",
    95: "雷暴",
    96: "雷暴伴冰雹",
    99: "强雷暴"
}


def get_weather():
    params = {
        "latitude": 23.13,
        "longitude": 113.27,
        "current_weather": "true",
        "timezone": "Asia/Shanghai"
    }
    try:
        r = requests.get("https://api.open-meteo.com/v1/forecast", params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
        cw = data["current_weather"]
        code = cw["weathercode"]
        temp = round(cw["temperature"])
        weather_txt = weather_code_map.get(code, "多云")
        return f"{weather_txt}，{temp}℃"
    except Exception as e:
        print("天气接口异常", e)
        return "天气暂时获取失败，记得照顾好自己"


def get_caihongpi():
    try:
        res = requests.get("https://api.shadiao.pro/chp", timeout=10)
        js = res.json()
        return js["data"]["text"]
    except Exception:
        return "今日也要开开心心"


def get_lizhi():
    try:
        res = requests.get("https://api.xygeng.cn/one", timeout=10)
        js = res.json()
        return js["data"]["content"]
    except Exception:
        return "保持热爱，奔赴美好"


def get_en_sentence():
    try:
        res = requests.get("https://api.vvhan.com/api/en", timeout=10)
        js = res.json()
        return js["data"]["content"]
    except Exception:
        return "Hope everything goes well."


def get_tip():
    try:
        res = requests.get("https://api.qqsuu.cn/api/dm-tips", timeout=10)
        js = res.json()
        return js["data"]["content"]
    except Exception:
        return "好好休息，照顾好自己"


def get_health():
    try:
        res = requests.get("https://api.qqsuu.cn/api/dm-health", timeout=10)
        js = res.json()
        return js["data"]["content"]
    except Exception:
        return "规律作息，身体健康最重要"


def get_lucky():
    try:
        res = requests.get("https://api.qqsuu.cn/api/dm-lucky", timeout=10)
        js = res.json()
        return js["data"]["content"]
    except Exception:
        return "今日好运在线"


def get_star(astro_name):
    try:
        res = requests.get(f"https://api.qqsuu.cn/api/dm-star?astro={astro_name}", timeout=10)
        js = res.json()
        return js["data"]["content"]
    except Exception:
        return "运势平稳，万事顺心"


def lunar_to_gregorian(lunar_year, lunar_month, lunar_day):
    """调用接口：农历转公历，返回 date 对象"""
    url = f"https://api.qqsuu.cn/api/lunar?type=lunar&year={lunar_year}&month={lunar_month}&day={lunar_day}"
    resp = requests.get(url, timeout=12)
    j = resp.json()
    solar_str = j["data"]["gregorian"]
    return datetime.strptime(solar_str, "%Y-%m-%d").date()


def get_next_lunar_birthday(lunar_month, lunar_day):
    """获取下一次农历月日对应的公历日期"""
    today = date.today()
    # 尝试今年、明年、后年
    for offset in [0, 1, 2]:
        ly = today.year + offset
        try:
            d = lunar_to_gregorian(ly, lunar_month, lunar_day)
            if d >= today:
                return d
        except Exception as e:
            print("农历转换接口异常", e)
    return None


def calc_birthday(birth_item):
    if not birth_item:
        return ""
    today = date.today()

    # 农历生日分支
    if isinstance(birth_item, dict) and birth_item.get("lunar") is True:
        lm = birth_item["month"]
        ld = birth_item["day"]
        next_birth = get_next_lunar_birthday(lm, ld)
        if next_birth is None:
            return "生日解析异常"
    else:
        # 公历生日分支
        b = datetime.strptime(birth_item, "%Y-%m-%d")
        next_birth = date(today.year, b.month, b.day)
        if next_birth < today:
            next_birth = date(today.year + 1, b.month, b.day)

    diff = (next_birth - today).days
    if diff == 0:
        return "🎂今天生日！生日快乐！"
    else:
        return f"还有{diff}天"


def calc_love_day(start_date):
    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    today = date.today()
    return (today - start).days


if __name__ == "__main__":
    token = get_access_token()
    if not token:
        print("access_token 获取失败")
        exit()
    today_str = datetime.now().strftime("%Y-%m-%d")
    love_days = calc_love_day(LOVE_START)
    b1_text = calc_birthday(BIRTHDAY1)
    b2_text = calc_birthday(BIRTHDAY2)
    b3_text = calc_birthday(BIRTHDAY3)
    weather_text = get_weather()
    chp_text = get_caihongpi() if SWITCH_CAIHONGPI else ""
    lizhi_text = get_lizhi() if SWITCH_LIZHI else ""
    en_text = get_en_sentence() if SWITCH_EN else ""
    tip_text = get_tip() if SWITCH_TIP else ""
    health_text = get_health() if SWITCH_HEALTH else ""
    lucky_text = get_lucky() if SWITCH_LUCKY else ""
    star_text = get_star(ASTRO) if SWITCH_STAR else ""

    print(f"DEBUG生日1:{b1_text}")
    print(f"DEBUG生日2:{b2_text}")

    data = {
        "date": {"value": today_str},
        "love_days": {"value": f"我们在一起{love_days}天"},
        "birthday1": {"value": b1_text},
        "birthday2": {"value": b2_text},
        "weather": {"value": weather_text},
        "caihongpi": {"value": chp_text},
        "lizhi": {"value": lizhi_text},
        "en": {"value": en_text},
        "tip": {"value": tip_text},
        "health": {"value": health_text},
        "lucky": {"value": lucky_text},
        "star": {"value": star_text}
    }
    for openid in USER_LIST:
        post_data = {
            "touser": openid,
            "template_id": TEMPLATE_ID,
            "data": data,
            "topcolor": "#FF6666"
        }
        url = f"https://api.weixin.qq.com/cgi-bin/message/template/send?access_token={token}"
        resp = requests.post(url, json=post_data, timeout=15)
        print(openid, resp.json())
