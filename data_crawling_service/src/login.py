import requests
import json
import re


def login_to_foody(
    email="batcan1003@gmail.com",
    password="Diyeph1@",
    save_cookie_path="../utils/foody_cookies.json",
):
    url_login = (
        "https://id.foody.vn/account/login?returnUrl=https://www.foody.vn/"
    )
    url_login_2 = (
        "https://id.foody.vn/dang-nhap?ReturnUrl=https://www.foody.vn/"
    )

    session = requests.Session()

    headers = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Language": "en-US,en;q=0.9,vi;q=0.8",
        "Connection": "keep-alive",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Upgrade-Insecure-Requests": "1",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36 Edg/136.0.0.0",
        "sec-ch-ua": '"Chromium";v="136", "Microsoft Edge";v="136", "Not.A/Brand";v="99"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
    }

    res = session.get(url_login, headers=headers)
    html = res.text

    token = get_csrf_token(html)
    if token is None:
        print("Không tìm thấy token")
        return None

    headers["Content-Type"] = "application/x-www-form-urlencoded"
    headers["Origin"] = "https://id.foody.vn"
    headers["Referer"] = (
        "https://id.foody.vn/account/login?returnUrl=https://www.foody.vn/"
    )

    data = {
        "__RequestVerificationToken": token,
        "Email": email,
        "Password": password,
        "RememberMe": "true",
    }

    res = session.post(url_login_2, headers=headers, data=data)

    html = res.text

    redirect_url = get_redirect_url(html)
    if redirect_url is None:
        print("Không tìm thấy redirect_url")
        return None

    res = session.get(redirect_url, headers=headers)

    for name, value in session.cookies.items():
        print(f"{name} = {value}")

    cookie_dict = requests.utils.dict_from_cookiejar(session.cookies)

    if save_cookie_path:
        with open(save_cookie_path, "w", encoding="utf-8") as f:
            json.dump(cookie_dict, f, ensure_ascii=False, indent=2)
        print(f"✅ Cookies đã được lưu vào {save_cookie_path}")

    return cookie_dict


def get_csrf_token(html):
    match = re.search(
        r'<input[^>]*name="__RequestVerificationToken"[^>]*value="([^"]+)"',
        html,
    )
    if match:
        return match.group(1)
    else:
        return None


def get_redirect_url(html):
    match = re.search(r"var\s+redirectUrl\s*=\s*'([^']+)'", html)
    if match:
        return match.group(1)
    else:
        return None


if __name__ == "__main__":
    login_to_foody()
