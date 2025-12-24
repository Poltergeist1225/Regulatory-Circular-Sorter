from dataclasses import dataclass

@dataclass
class Circular:
    def __init__(
        self,
        regulator,
        source,
        pdf_url,
        title=None,
        published_date=None,
        discovered_at=None
    ):
        self.regulator = regulator
        self.source = source
        self.pdf_url = pdf_url
        self.title = title
        self.published_date = published_date
        self.discovered_at = discovered_at

    def to_dict(self):
        return {
            "regulator": self.regulator,
            "source": self.source,
            "pdf_url": self.pdf_url,
            "title": self.title,
            "published_date": self.published_date,
            "discovered_at": self.discovered_at,
        }
