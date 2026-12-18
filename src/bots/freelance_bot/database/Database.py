from dataclasses import dataclass

from bot_engine.database.Database import BaseDatabase


@dataclass
class Database(BaseDatabase):
    """Bot database: engine users/cache + domain repositories on the same Mongo client."""
    pass
