from abc import ABC, abstractmethod

class BaseSite(ABC):
    key = ""
    name = ""
    def __init__(self, driver, conf, logger):
        self.d = driver
        self.conf = conf
        self.log = logger

    @abstractmethod
    def open_home(self) -> bool: ...

    @abstractmethod
    def login(self) -> bool: ...

    @abstractmethod
    def verify_logged_in(self) -> bool: ...
