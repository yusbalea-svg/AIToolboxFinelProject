from playwright.sync_api import Page


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def wait_for_url(self, url_fragment: str, timeout: int = 10_000) -> None:
        self.page.wait_for_url(f"**{url_fragment}**", timeout=timeout)

    def wait_for_visible(self, locator, timeout: int = 10_000):
        locator.wait_for(state="visible", timeout=timeout)
        return locator
