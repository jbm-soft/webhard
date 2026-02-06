from app.sites.megafile import MegafileSite
from app.sites.generic import GenericHeuristicSite

def site_classes():
    return {
        "megafile": MegafileSite,
        "smartfile": GenericHeuristicSite,
        "bigfile": GenericHeuristicSite,
        "filecity": GenericHeuristicSite,
        "me2disk": GenericHeuristicSite,
        "filejo": GenericHeuristicSite,
        "sharebox": GenericHeuristicSite,
        "filesun": GenericHeuristicSite,
        "filecast": GenericHeuristicSite,
        "filemong": GenericHeuristicSite,
        "filestar": GenericHeuristicSite,
        "ssadafile": GenericHeuristicSite,
        "yesfile": GenericHeuristicSite,
    }
