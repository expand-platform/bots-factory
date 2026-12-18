"""HTML listing scraper. Unused while scan goes through FreelanceHuntApi."""

from dataclasses import dataclass, field
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from bot_engine.parsers.BaseParser import BaseParser, ParserBlockedError, ParserError
from bots.freelance_bot.config.BotConfig import BotConfig
from bots.freelance_bot.models.ProjectCard import ProjectCard
from bots.freelance_bot.parser.html_types import LoginFormElement, ProjectCardElement

BASE_URL = "https://freelancehunt.com"
PROJECTS_URL = f"{BASE_URL}/projects"
LOGIN_URL = f"{BASE_URL}/profile/login"

# query param for projects pagination
PROJECTS_PAGE_QUERY_PARAM = "page"



@dataclass
class FreelanceHuntParser(BaseParser):
    ARTICLE_SELECTOR = 'article.widget.project-card[data-project-id], article[data-project-id]'
    config: BotConfig = field(kw_only=True)

    def ensure_session(self) -> None:
        html = self._get_listing(
            PROJECTS_URL,
            referer=f"{BASE_URL}/",
            sec_fetch_site="none",
        )
        if self._session_is_ready(html):
            return
        if self.is_blocked_html(html):
            title = self._html_title(html)
            detail = f"Cloudflare/captcha on {PROJECTS_URL}"
            if title:
                detail += f" | title={title}"
            raise ParserBlockedError(detail)
        self._login()
        html = self._get_listing(PROJECTS_URL, referer=LOGIN_URL)
        if self._session_is_ready(html):
            return
        if self.is_blocked_html(html):
            title = self._html_title(html)
            detail = f"Cloudflare/captcha after login | url={PROJECTS_URL}"
            if title:
                detail += f" | title={title}"
            raise ParserBlockedError(detail)
        raise ParserError("FreelanceHunt login failed or session is invalid")

    @staticmethod
    def build_projects_listing_url(page: int) -> str:
        """Build FreelanceHunt projects listing URL for a 1-based page index."""
        if page <= 1:
            return PROJECTS_URL
        return f"{PROJECTS_URL}?{PROJECTS_PAGE_QUERY_PARAM}={page}"

    def fetch_projects(self, pages: int) -> list[ProjectCard]:
        self.ensure_session()
        projects: list[ProjectCard] = []
        seen_ids: set[int] = set()
        referer = f"{BASE_URL}/"

        for page in range(1, pages + 1):
            url = self.build_projects_listing_url(page)
            html = self._fetch_listing_page(url, referer=referer)
            for project in self._parse_projects_page(html):
                if project.project_id in seen_ids:
                    continue
                seen_ids.add(project.project_id)
                projects.append(project)

            referer = url

        return projects

    def _fetch_listing_page(self, url: str, *, referer: str) -> str:
        html = self._get_listing(url, referer=referer)
        if self._listing_needs_login(html):
            self._login()
            html = self._get_listing(url, referer=LOGIN_URL)
        if self.is_blocked_html(html):
            title = self._html_title(html)
            detail = f"Blocked while fetching {url}"
            if title:
                detail += f" | title={title}"
            raise ParserBlockedError(detail)
        if self._looks_like_login_page(html):
            raise ParserBlockedError(f"Redirected to login on {url}")
        return html

    def _get_listing(
        self,
        url: str,
        *,
        referer: str,
        sec_fetch_site: str = "same-origin",
    ) -> str:
        return self.fetch_page(
            url,
            headers={"Referer": referer, "Sec-Fetch-Site": sec_fetch_site},
            allow_forbidden=True,
        )

    def _session_is_ready(self, html: str) -> bool:
        return (
            not self.is_blocked_html(html)
            and not self._looks_like_login_page(html)
            and self._has_project_cards(html)
        )

    def _listing_needs_login(self, html: str) -> bool:
        if self.is_blocked_html(html):
            return False
        return self._looks_like_login_page(html) or not html.strip()

    def _has_project_cards(self, html: str) -> bool:
        return bool(BeautifulSoup(html, "html.parser").select(self.ARTICLE_SELECTOR))

    def _login(self) -> None:
        if not self.config.fh_login or not self.config.fh_password:
            raise ParserError("FH_LOGIN or FH_PASSWORD is empty in .env")

        print(
            f"🔐 FreelanceHunt: logging in as {self.config.fh_login} "
            f"(password set, {len(self.config.fh_password)} chars)"
        )
        response = self.request_page(
            LOGIN_URL,
            headers={"Referer": PROJECTS_URL, "Sec-Fetch-Site": "same-origin"},
            allow_forbidden=True,
        )
        login_page_html = response.text
        if response.status_code >= 400 or self.is_blocked_html(login_page_html):
            raise ParserBlockedError(self.describe_response(response))

        soup = BeautifulSoup(login_page_html, "html.parser")
        form: LoginFormElement | None = soup.select_one("#login_form") or soup.find("form")
        if not form:
            raise ParserError(
                f"Login form not found on FreelanceHunt | {self.describe_response(response)}"
            )

        action = form.get("action") or LOGIN_URL
        login_url = urljoin(BASE_URL, action)
        payload = self._build_login_payload(form)
        print(
            "🔐 FreelanceHunt: posting form fields "
            f"{ {name: ('set' if value else 'empty') for name, value in payload.items()} }"
        )

        posted = self.request_page(
            login_url,
            method="POST",
            data=payload,
            headers={
                "Referer": LOGIN_URL,
                "Origin": BASE_URL,
            },
            allow_forbidden=True,
        )
        if posted.status_code >= 400 or self.is_blocked_html(posted.text):
            raise ParserError(f"Login POST failed | {self.describe_response(posted)}")
        if self._looks_like_login_page(posted.text):
            hint = self._login_error_text(posted.text)
            detail = "FreelanceHunt rejected login (still on login form)"
            if hint:
                detail += f": {hint}"
            raise ParserError(f"{detail} | {self.describe_response(posted)}")

    def _parse_projects_page(self, html: str) -> list[ProjectCard]:
        soup = BeautifulSoup(html, "html.parser")
        projects: list[ProjectCard] = []

        articles: list[ProjectCardElement] = soup.select(self.ARTICLE_SELECTOR)
        for article in articles:
            project = self._parse_project_card(article)
            if project:
                projects.append(project)

        return projects

    def _parse_project_card(self, article: ProjectCardElement) -> ProjectCard | None:
        raw_id = article.get("data-project-id")
        if not raw_id:
            return None
 
        try:
            project_id = int(str(raw_id).strip())
        except ValueError:
            return None

        if self._is_premium_card(article):
            return None

        title_link = article.select_one('h2[itemprop="name"] a.project-link')
        if not title_link:
            title_link = article.select_one("a.project-link")
        if not title_link:
            return None

        title = title_link.get_text(strip=True)
        url = urljoin(BASE_URL, title_link.get("href", "").strip())
        if not title or not url:
            return None

        excerpt_el = article.select_one('p.project-description[itemprop="description"]')
        excerpt = excerpt_el.get_text("\n", strip=True) if excerpt_el else ""

        published_el = article.select_one("span.project-date")
        published_at = published_el.get_text(strip=True) if published_el else ""

        return ProjectCard(
            project_id=project_id,
            title=title,
            url=url,
            excerpt=excerpt,
            published_at=published_at,
            budget=self._parse_budget(article),
            categories=self._parse_categories(article),
        )

    @staticmethod
    def _is_premium_card(article: ProjectCardElement) -> bool:
        classes = " ".join(article.get("class") or []).lower()
        if "premium" in classes:
            return True
        if article.select_one(".badge--premium, span.badge--premium"):
            return True
        for node in article.select(".badge, .project-badge, .project-label"):
            text = " ".join(node.get_text(" ", strip=True).lower().split())
            if "преміум" in text or "премиум" in text or text == "premium":
                return True
        return False

    @staticmethod
    def _parse_budget(article: ProjectCardElement) -> str:
        node = article.select_one("span.project-stat.budget, .project-stat.budget")
        if not node:
            return ""
        return " ".join(node.get_text(" ", strip=True).split())

    @staticmethod
    def _parse_categories(article: ProjectCardElement) -> tuple[str, ...]:
        labels: list[str] = []
        seen: set[str] = set()
        nodes = article.select(".project-skills a.project-skill")
        if not nodes:
            nodes = article.select("a.project-skill")
        for node in nodes:
            label = " ".join(node.get_text(" ", strip=True).split())
            if not label:
                continue
            lowered = label.lower()
            if lowered in {"преміум", "премиум", "premium"}:
                continue
            if lowered in seen:
                continue
            seen.add(lowered)
            labels.append(label)
        return tuple(labels)

    def _build_login_payload(self, form: LoginFormElement) -> dict[str, str]:
        payload: dict[str, str] = {}

        for field in form.find_all(["input", "button"]):
            name = field.get("name")
            if not name:
                continue
            field_type = (field.get("type") or "").lower()
            if field.name == "button":
                field_type = field_type or "submit"
            if field_type in {"image"}:
                continue
            if field_type in {"submit", "button"}:
                payload[name] = field.get("value") or field.get_text(" ", strip=True)
                continue
            payload[name] = field.get("value") or ""

        login_field = self._find_field_name(payload, ("login", "email", "username"))
        password_field = self._find_field_name(payload, ("password",))

        if login_field:
            payload[login_field] = self.config.fh_login
        else:
            payload["login"] = self.config.fh_login

        if password_field:
            payload[password_field] = self.config.fh_password
        else:
            payload["password"] = self.config.fh_password

        return payload

    @staticmethod
    def _find_field_name(payload: dict[str, str], candidates: tuple[str, ...]) -> str | None:
        by_lower = {name.lower(): name for name in payload}
        for candidate in candidates:
            if candidate in by_lower:
                return by_lower[candidate]
        return None

    @staticmethod
    def _login_error_text(html: str) -> str:
        soup = BeautifulSoup(html, "html.parser")
        for selector in (
            ".alert-danger",
            ".alert-error",
            ".form-error",
            ".invalid-feedback",
            ".error",
            ".alert",
        ):
            for node in soup.select(selector):
                text = " ".join(node.get_text(" ", strip=True).split())
                if text:
                    return text
        return ""

    @staticmethod
    def _looks_like_login_page(html: str) -> bool:
        lowered = html.lower()
        if "/profile/login" in lowered and 'type="password"' in lowered:
            return True
        if 'name="password"' in lowered and "project-card" not in lowered:
            return True
        return False
