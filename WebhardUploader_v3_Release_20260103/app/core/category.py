
from app.core.site_config import load_categories

class CategoryMap:
    def __init__(self):
        self.cats = load_categories()

    def mains(self, site_name:str):
        return list((self.cats.get(site_name) or {}).keys())

    def subs(self, site_name:str, main:str):
        site = self.cats.get(site_name) or {}
        return list(site.get(main) or [])

    def validate(self, site_name, main, sub)->bool:
        return sub in set(self.subs(site_name, main))
