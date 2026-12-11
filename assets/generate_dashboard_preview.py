from pathlib import Path

from openpyxl import load_workbook
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent.parent
EXCEL_FILE = ROOT / "exports" / "ecommerce_report.xlsx"
OUTPUT_FILE = ROOT / "assets" / "dashboard_preview.png"

WIDTH, HEIGHT = 1440, 960

BG = "#F2F5FA"
NAVY = "#172B4D"
BLUE = "#356AE6"
TEAL = "#16A6A1"
PURPLE = "#8664D8"
ORANGE = "#E69A42"
TEXT = "#25344A"
MUTED = "#718096"
WHITE = "#FFFFFF"
LIGHT = "#E8EDF5"


def load_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]

    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


FONT_TITLE = load_font(36, True)
FONT_SUBTITLE = load_font(17)
FONT_LABEL = load_font(16, True)
FONT_VALUE = load_font(34, True)
FONT_SECTION = load_font(21, True)
FONT_BODY = load_font(17)
FONT_SMALL = load_font(14)


def draw_card(draw, xy, fill=WHITE, radius=18):
    draw.rounded_rectangle(
        xy,
        radius=radius,
        fill=fill
    )


def main():
    if not EXCEL_FILE.exists():
        raise FileNotFoundError(
            f"Excel report not found: {EXCEL_FILE}"
        )

    workbook = load_workbook(
        EXCEL_FILE,
        data_only=True,
        read_only=False
    )

    if "Dashboard" not in workbook.sheetnames:
        raise ValueError("Dashboard worksheet not found.")

    sheet = workbook["Dashboard"]

    metrics = [
        ("TOTAL PRODUCTS", sheet["A5"].value, BLUE),
        ("CATEGORIES", sheet["C5"].value, TEAL),
        ("AVERAGE PRICE", sheet["E5"].value, PURPLE),
        ("TOTAL STOCK", sheet["G5"].value, ORANGE),
        ("PRODUCT VARIANTS", sheet["A8"].value, BLUE),
    ]

    categories = []
    row = 12

    while sheet.cell(row=row, column=1).value is not None:
        categories.append({
            "name": str(sheet.cell(row=row, column=1).value),
            "products": sheet.cell(row=row, column=2).value or 0,
            "average_price": sheet.cell(row=row, column=3).value or 0,
            "stock": sheet.cell(row=row, column=4).value or 0,
        })
        row += 1

    workbook.close()

    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    # Header
    draw.rounded_rectangle(
        (0, 0, WIDTH, 180),
        radius=0,
        fill=NAVY
    )

    draw.text(
        (70, 48),
        "E-COMMERCE DATA EXTRACTOR",
        font=FONT_TITLE,
        fill=WHITE
    )

    draw.text(
        (73, 108),
        "PRODUCT EXTRACTION & CATEGORY PERFORMANCE",
        font=FONT_SUBTITLE,
        fill="#C5D1E2"
    )

    draw.rounded_rectangle(
        (1170, 62, 1365, 112),
        radius=22,
        fill="#29466F"
    )

    draw.text(
        (1200, 77),
        "PROJECT REPORT",
        font=FONT_SMALL,
        fill=WHITE
    )

    # KPI cards
    card_width = 244
    card_gap = 24
    start_x = 70
    card_y = 220
    card_height = 145

    for index, (label, value, accent) in enumerate(metrics):
        x = start_x + index * (card_width + card_gap)

        draw_card(
            draw,
            (x, card_y, x + card_width, card_y + card_height)
        )

        draw.rounded_rectangle(
            (x + 20, card_y + 20, x + 27, card_y + 120),
            radius=4,
            fill=accent
        )

        draw.text(
            (x + 43, card_y + 27),
            label,
            font=FONT_LABEL,
            fill=MUTED
        )

        if isinstance(value, float):
            value_text = f"{value:,.2f}"
        elif isinstance(value, (int, float)):
            value_text = f"{value:,}"
        else:
            value_text = str(value or 0)

        draw.text(
            (x + 43, card_y + 70),
            value_text,
            font=FONT_VALUE,
            fill=TEXT
        )

    # Category chart panel
    panel_x1, panel_y1 = 70, 405
    panel_x2, panel_y2 = 850, 865

    draw_card(
        draw,
        (panel_x1, panel_y1, panel_x2, panel_y2)
    )

    draw.text(
        (105, 440),
        "PRODUCTS BY CATEGORY",
        font=FONT_SECTION,
        fill=TEXT
    )

    draw.text(
        (105, 477),
        "Number of products collected from each category",
        font=FONT_SMALL,
        fill=MUTED
    )

    max_products = max(
        [item["products"] for item in categories] or [1]
    )

    chart_left = 270
    chart_right = 790
    chart_top = 545
    bar_height = 42
    bar_gap = 48

    for index, item in enumerate(categories):
        y = chart_top + index * bar_gap

        draw.text(
            (105, y + 9),
            item["name"],
            font=FONT_BODY,
            fill=TEXT
        )

        draw.rounded_rectangle(
            (chart_left, y, chart_right, y + bar_height),
            radius=10,
            fill=LIGHT
        )

        bar_width = int(
            (item["products"] / max_products)
            * (chart_right - chart_left)
        )

        draw.rounded_rectangle(
            (chart_left, y, chart_left + bar_width, y + bar_height),
            radius=10,
            fill=BLUE
        )

        draw.text(
            (chart_left + bar_width + 12, y + 10),
            str(item["products"]),
            font=FONT_BODY,
            fill=TEXT
        )

    # Category summary panel
    table_x1, table_y1 = 880, 405
    table_x2, table_y2 = 1370, 865

    draw_card(
        draw,
        (table_x1, table_y1, table_x2, table_y2)
    )

    draw.text(
        (915, 440),
        "CATEGORY SUMMARY",
        font=FONT_SECTION,
        fill=TEXT
    )

    draw.text(
        (915, 477),
        "Extracted product statistics",
        font=FONT_SMALL,
        fill=MUTED
    )

    draw.text(
        (915, 535),
        "CATEGORY",
        font=FONT_SMALL,
        fill=MUTED
    )

    draw.text(
        (1120, 535),
        "AVG. PRICE",
        font=FONT_SMALL,
        fill=MUTED
    )

    draw.text(
        (1260, 535),
        "STOCK",
        font=FONT_SMALL,
        fill=MUTED
    )

    for index, item in enumerate(categories):
        y = 580 + index * 62

        draw.line(
            (915, y - 12, 1335, y - 12),
            fill=LIGHT,
            width=2
        )

        draw.text(
            (915, y),
            item["name"][:17],
            font=FONT_BODY,
            fill=TEXT
        )

        draw.text(
            (1120, y),
            f'{item["average_price"]:,.1f}',
            font=FONT_BODY,
            fill=TEXT
        )

        draw.text(
            (1260, y),
            f'{item["stock"]:,}',
            font=FONT_BODY,
            fill=TEXT
        )

    # Footer
    draw.text(
        (72, 910),
        "Python  |  Requests  |  BeautifulSoup  |  Pandas  |  OpenPyXL",
        font=FONT_SMALL,
        fill=MUTED
    )

    draw.text(
        (1110, 910),
        "DEMO DATA REPORT",
        font=FONT_SMALL,
        fill=MUTED
    )

    image.save(OUTPUT_FILE, quality=95)

    print("Dashboard preview created successfully.")
    print(f"Image: {OUTPUT_FILE}")
    print(f"Categories: {len(categories)}")
    print(f"Image size: {WIDTH}x{HEIGHT}")


if __name__ == "__main__":
    main()
