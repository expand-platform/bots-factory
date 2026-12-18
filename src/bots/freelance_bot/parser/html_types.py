"""BeautifulSoup aliases for FreelanceHunt markup (IDE hints only)."""

from bs4 import Tag

# article.widget.project-card[data-project-id] on /projects
ProjectCardElement = Tag

# <form> on /profile/login
LoginFormElement = Tag
