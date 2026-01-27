# src/chart/components/table_chart.py
# This file defines a TableChart class that extends the Chart base class.

import pandas as pd
import html
from pyecharts.components import Table
from chart.base import BaseChart


class TableChart(BaseChart):

    def render(self, show_index: bool = False, max_rows: int = 50):
        """
        Render the table as custom HTML (not using pyecharts)
        """
        headers, rows = self._prepare_table_data(show_index=show_index, max_rows=max_rows)
        # load external CSS (will search src/chart/css/table.css among other locations)
        custom_css = self.load_css("table.css")

        parts: list[str] = []
        parts.append('<table class="fl-table">\n')

        # Header (escape to avoid breaking HTML / injection)
        parts.append("<thead><tr>")
        parts.append("".join(f"<th>{html.escape(str(h))}</th>" for h in headers))
        parts.append("</tr></thead>\n")

        # Body
        parts.append("<tbody>\n")
        for row in rows:
            parts.append("<tr>")
            parts.append("".join(f"<td>{html.escape(str(cell))}</td>" for cell in row))
            parts.append("</tr>\n")
        parts.append("</tbody>\n</table>")

        return custom_css + "".join(parts)

    def _prepare_table_data(self, show_index: bool = False, max_rows: int = 100):
        """
        Prepare data for table display
        """

        df = self.data.copy()

        if len(df) > max_rows:
            # Take the last N rows instead of the first N rows
            df = df.tail(max_rows)

        headers = df.columns.tolist()

        if show_index:
            # Add index as first column
            headers = ["Index"] + headers
            rows = [
                [str(idx)] + list(row) for idx, row in enumerate(df.values.tolist(), 1)
            ]
        else:
            rows = df.values.tolist()

        return headers, rows

    def _build_table(self, show_index: bool = False, max_rows: int = 100) -> Table:
        """
        Build the table component
        """
        # Prepare table data
        headers, rows = self._prepare_table_data(
            show_index=show_index, max_rows=max_rows
        )

        # Create table component
        table = Table()

        # Add data to table
        table.add(headers, rows)

        # Set table title
        table.set_global_opts(title_opts={"text": self.chart_model.title})

        return table
