
import json
from pathlib import Path

import pandas as pd

from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter


class DataExporter:

    def __init__(self, export_dir="exports"):
        self.export_dir = Path(export_dir)
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def prepare_products(self, products):
        rows = []

        for product in products:
            row = {
                key: value
                for key, value in product.items()
                if key != "variants"
            }

            row["variants"] = json.dumps(
                product.get("variants", []),
                ensure_ascii=False
            )

            rows.append(row)

        return pd.DataFrame(rows)

    def prepare_variants(self, products):
        rows = []

        for product in products:
            for variant in product.get("variants", []):
                rows.append({
                    "product_id": product.get("product_id"),
                    "product_name": product.get("name"),
                    "color": variant.get("color"),
                    "price": variant.get("price"),
                    "sku": variant.get("sku"),
                    "stock": variant.get("stock")
                })

        return pd.DataFrame(rows)

    def prepare_dashboard(self, products):
        dataframe = pd.DataFrame(products)

        if dataframe.empty:
            return {
                "total_products": 0,
                "total_categories": 0,
                "average_price": 0,
                "total_stock": 0,
                "total_variants": 0,
                "category_summary": []
            }

        dataframe["price"] = pd.to_numeric(
            dataframe["price"],
            errors="coerce"
        )

        dataframe["stock"] = pd.to_numeric(
            dataframe["stock"],
            errors="coerce"
        )

        category_summary = []

        for category, group in dataframe.groupby(
            "category",
            dropna=False
        ):
            category_summary.append({
                "category": category or "Uncategorized",
                "products": len(group),
                "average_price": group["price"].mean(),
                "total_stock": group["stock"].sum()
            })

        category_summary.sort(
            key=lambda item: item["category"]
        )

        return {
            "total_products": len(dataframe),
            "total_categories": dataframe["category"].nunique(),
            "average_price": dataframe["price"].mean(),
            "total_stock": dataframe["stock"].sum(),
            "total_variants": sum(
                len(product.get("variants", []))
                for product in products
            ),
            "category_summary": category_summary
        }

    def style_data_sheet(self, worksheet):
        header_fill = PatternFill(
            fill_type="solid",
            fgColor="17365D"
        )

        header_font = Font(
            bold=True,
            color="FFFFFF"
        )

        for cell in worksheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        worksheet.freeze_panes = "A2"

        if worksheet.max_row > 1:
            worksheet.auto_filter.ref = worksheet.dimensions

        for column in worksheet.columns:
            max_length = max(
                len(str(cell.value or ""))
                for cell in column
            )

            column_letter = get_column_letter(
                column[0].column
            )

            worksheet.column_dimensions[
                column_letter
            ].width = min(max_length + 3, 45)

        for row in worksheet.iter_rows(min_row=2):
            for cell in row:
                if cell.value is None:
                    continue

                header = str(
                    worksheet.cell(
                        row=1,
                        column=cell.column
                    ).value
                ).lower()

                if "price" in header:
                    cell.number_format = "0.00"

    def create_dashboard(self, worksheet, dashboard):
        title_fill = PatternFill(
            fill_type="solid",
            fgColor="17365D"
        )

        header_fill = PatternFill(
            fill_type="solid",
            fgColor="1F4E78"
        )

        metric_fill = PatternFill(
            fill_type="solid",
            fgColor="D9EAF7"
        )

        # Dashboard title
        worksheet.merge_cells("A1:H1")

        title = worksheet["A1"]
        title.value = "E-COMMERCE DATA EXTRACTOR"
        title.font = Font(
            size=18,
            bold=True,
            color="FFFFFF"
        )
        title.fill = title_fill
        title.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

        worksheet.row_dimensions[1].height = 35

        worksheet.merge_cells("A2:H2")
        worksheet["A2"] = (
            "Product extraction and category performance report"
        )
        worksheet["A2"].font = Font(
            italic=True,
            color="666666"
        )

        # KPI metrics
        metrics = [
            ("A4", "A5", "Total Products",
             dashboard["total_products"]),

            ("C4", "C5", "Categories",
             dashboard["total_categories"]),

            ("E4", "E5", "Average Price",
             dashboard["average_price"]),

            ("G4", "G5", "Total Product Stock",
             dashboard["total_stock"]),

            ("A7", "A8", "Total Variants",
             dashboard["total_variants"])
        ]

        for label_cell, value_cell, label_text, metric_value in metrics:
            label = worksheet[label_cell]
            label.value = label_text
            label.fill = header_fill
            label.font = Font(
                bold=True,
                color="FFFFFF"
            )
            label.alignment = Alignment(
                horizontal="center"
            )

            value = worksheet[value_cell]
            value.value = (
                metric_value
                if pd.notna(metric_value)
                else 0
            )
            value.fill = metric_fill
            value.font = Font(
                size=14,
                bold=True,
                color="17365D"
            )
            value.alignment = Alignment(
                horizontal="center"
            )

        worksheet["E5"].number_format = "0.00"

        # Category summary
        worksheet["A10"] = "CATEGORY PERFORMANCE"
        worksheet["A10"].font = Font(
            bold=True,
            size=13,
            color="17365D"
        )

        headers = [
            "Category",
            "Products",
            "Average Price",
            "Total Stock"
        ]

        header_row = 11

        for column, header in enumerate(headers, start=1):
            cell = worksheet.cell(
                row=header_row,
                column=column,
                value=header
            )
            cell.fill = header_fill
            cell.font = Font(
                bold=True,
                color="FFFFFF"
            )
            cell.alignment = Alignment(
                horizontal="center"
            )

        for row_number, item in enumerate(
            dashboard["category_summary"],
            start=12
        ):
            worksheet.cell(
                row=row_number,
                column=1,
                value=item["category"]
            )

            worksheet.cell(
                row=row_number,
                column=2,
                value=item["products"]
            )

            worksheet.cell(
                row=row_number,
                column=3,
                value=(
                    item["average_price"]
                    if pd.notna(item["average_price"])
                    else 0
                )
            )

            worksheet.cell(
                row=row_number,
                column=4,
                value=item["total_stock"]
            )

            worksheet.cell(
                row=row_number,
                column=3
            ).number_format = "0.00"

        last_row = 11 + len(
            dashboard["category_summary"]
        )

        # Charts
        if dashboard["category_summary"]:
            categories = Reference(
                worksheet,
                min_col=1,
                min_row=12,
                max_row=last_row
            )

            # Chart 1: Product count
            product_chart = BarChart()
            product_chart.type = "col"
            product_chart.style = 10
            product_chart.title = "Products by Category"
            product_chart.y_axis.title = "Number of Products"
            product_chart.x_axis.title = "Category"

            product_data = Reference(
                worksheet,
                min_col=2,
                min_row=11,
                max_row=last_row
            )

            product_chart.add_data(
                product_data,
                titles_from_data=True
            )
            product_chart.set_categories(categories)
            product_chart.height = 8
            product_chart.width = 15

            worksheet.add_chart(
                product_chart,
                "F11"
            )

            # Chart 2: Average price
            price_chart = BarChart()
            price_chart.type = "col"
            price_chart.style = 11
            price_chart.title = "Average Price by Category"
            price_chart.y_axis.title = "Average Price"
            price_chart.x_axis.title = "Category"

            price_data = Reference(
                worksheet,
                min_col=3,
                min_row=11,
                max_row=last_row
            )

            price_chart.add_data(
                price_data,
                titles_from_data=True
            )
            price_chart.set_categories(categories)
            price_chart.height = 8
            price_chart.width = 15

            worksheet.add_chart(
                price_chart,
                "F27"
            )

        widths = {
            "A": 25,
            "B": 16,
            "C": 20,
            "D": 18,
            "E": 15,
            "F": 15,
            "G": 20,
            "H": 15
        }

        for column, width in widths.items():
            worksheet.column_dimensions[column].width = width

        worksheet.freeze_panes = "A11"

    def export_csv(self, products):
        dataframe = self.prepare_products(products)

        file_path = self.export_dir / "products.csv"

        dataframe.to_csv(
            file_path,
            index=False,
            encoding="utf-8-sig"
        )

        return file_path

    def export_excel(self, products):
        products_df = self.prepare_products(products)
        variants_df = self.prepare_variants(products)
        dashboard = self.prepare_dashboard(products)

        file_path = (
            self.export_dir / "ecommerce_report.xlsx"
        )

        with pd.ExcelWriter(
            file_path,
            engine="openpyxl"
        ) as writer:

            dashboard_sheet = writer.book.create_sheet(
                "Dashboard",
                0
            )

            self.create_dashboard(
                dashboard_sheet,
                dashboard
            )

            products_df.to_excel(
                writer,
                sheet_name="Products",
                index=False
            )

            variants_df.to_excel(
                writer,
                sheet_name="Variants",
                index=False
            )

            self.style_data_sheet(
                writer.sheets["Products"]
            )

            self.style_data_sheet(
                writer.sheets["Variants"]
            )

        return file_path

    def export_all(self, products):
        csv_path = self.export_csv(products)
        excel_path = self.export_excel(products)

        return {
            "csv": csv_path,
            "excel": excel_path
        }
