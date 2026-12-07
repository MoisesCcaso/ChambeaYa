from abc import ABC, abstractmethod


class ICertificateRenderer(ABC):
    """Port for rendering certificate artifacts (PDF documents and QR images)."""

    @abstractmethod
    def render_pdf(self, certificate):
        pass

    @abstractmethod
    def render_qr(self, verification_url):
        pass
