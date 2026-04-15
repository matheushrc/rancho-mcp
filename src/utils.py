import asyncio
import json
import time
from typing import Any, cast

from loguru import logger
from playwright.async_api import async_playwright

from src.core.settings import COOKIES_PATH


async def validate_cookies(cookies: list[dict[str, Any]]) -> bool:
    """Valida se os cookies fornecidos são válidos fazendo uma requisição de teste."""
    # Check if any cookie has expired
    for cookie in cookies:
        if time.time() > cookie["expires"]:
            return False
    return True


async def get_cookies() -> dict[str, str]:
    """Waits for the shopping cart button to be clickable and extracts cookies.
    No login required - assumes user is already logged in.
    Returns a dictionary with cookie names as keys and values as values.
    """
    logger.debug(f"Reading cookies from: {COOKIES_PATH}")

    with open(COOKIES_PATH) as f:
        cookies_list = json.load(f)

        if await validate_cookies(cookies_list):
            logger.info("Cookies are still valid.")
            return {cookie["name"]: cookie["value"] for cookie in cookies_list}

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        # Vai para a página principal
        await page.goto("https://www.celeiro.com.br/")

        # Aguarda o botão do carrinho estar visível e clicável
        cart_button_selector = 'button[title="Carrinho"]'
        await page.wait_for_selector(
            cart_button_selector,
            state="visible",
            timeout=60000,
        )

        # Extrai os cookies
        all_cookies = await context.cookies()
        cookies_list = []
        for c in all_cookies:
            if c.get("name") in {"vip-token", "sessao-id"}:
                cookie_dict = cast("dict[str, Any]", c)
                cookies_list.append(
                    {
                        "name": cookie_dict["name"],
                        "value": cookie_dict["value"],
                        "expires": cookie_dict["expires"],
                    }
                )

        # Salva os cookies em um arquivo JSON
        with open(COOKIES_PATH, "w") as f:
            json.dump(cookies_list, f, indent=4)

        await browser.close()

        return {cookie["name"]: cookie["value"] for cookie in cookies_list}


if __name__ == "__main__":
    asyncio.run(get_cookies())
