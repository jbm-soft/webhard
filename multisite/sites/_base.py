from __future__ import annotations
from abc import ABC, abstractmethod

class SiteAdapter(ABC):
    code: str = ""
    name: str = ""

    def __init__(self, driver, logger):
        self.d = driver
        self.log = logger

    @abstractmethod
    def open_site(self) -> bool: ...

    @abstractmethod
    def login(self, uid: str, pw: str) -> bool: ...

    @abstractmethod
    def goto_write(self) -> bool: ...
