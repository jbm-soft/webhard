from .megafile import MegafileAdapter

SITE_REGISTRY = {
    "megafile": MegafileAdapter,
}

def get_site_adapter(code: str):
    return SITE_REGISTRY.get(code)
