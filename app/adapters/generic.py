from ..core.login_heuristics import generic_login
class GenericBot:
    def __init__(self, driver, site_conf):
        self.d = driver
        self.conf = site_conf

    def open_site(self):
        self.d.get(self.conf['base_url'])
        return True

    def login(self, uid, pw):
        ok, msg = generic_login(self.d, self.conf['base_url'], uid, pw, self.conf)
        return ok
