from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from weasyprint import HTML

from config.settings import get_settings
from db.models import Booking


class ContractGenerator:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.template_env = Environment(
            loader=FileSystemLoader("pdf/templates"),
            autoescape=select_autoescape(["html", "xml"]),
        )

    def generate(self, booking: Booking) -> Path:
        template = self.template_env.get_template("contract.html")
        html_content = template.render(
            company_name=self.settings.contract_company_name,
            booking=booking,
            user=booking.user,
            excursion=booking.excursion,
        )
        output_dir = Path(self.settings.media_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        target = output_dir / f"contract_booking_{booking.id}.pdf"
        HTML(string=html_content).write_pdf(target)
        return target
