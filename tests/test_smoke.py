import pytest


class TestSmoke:
    def test_page_title_is_not_empty(self):
        title = self.page.title()
        assert title, "Page title should not be empty after navigating to BASE_URL"
