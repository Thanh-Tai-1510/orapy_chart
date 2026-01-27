# src/chart/components/line_chart.py
# This file defines a LineChart class that extends the Chart base class.

import os
import gc
import tempfile
from pathlib import Path
from pyecharts.charts import Line
from pyecharts import options as opts
from pyecharts.commons.utils import JsCode
from chart.base import BaseChart
from pyecharts.render import make_snapshot
from snapshot_selenium import snapshot
import pandas as pd

from chart.components.table import TableChart


class LineChart(BaseChart):

    def render(self, horizontal=False, is_area=False):
        try:
            line = self._build_line_chart(
                horizontal=horizontal, for_image=False, is_area=is_area
            )
            self.html = line.render_embed()

            del line
            gc.collect()

            return self.html

        except Exception as e:
            raise RuntimeError(f"LineChart renders to HTML failed.\nError: {str(e)}")

    def render_base64(self, horizontal=False, is_area=False):
        try:
            import base64

            with tempfile.TemporaryDirectory(prefix="orapy_chart_") as tmpdir:
                tmpdir_path = Path(tmpdir)
                tmp_html = tmpdir_path / "chart.html"
                tmp_png = tmpdir_path / "chart.png"

                # Render HTML to temp file then snapshot to PNG
                self._build_line_chart(
                    horizontal=horizontal,
                    for_image=True,
                    render_path=str(tmp_html),
                    is_area=is_area,
                )
                make_snapshot(snapshot, str(tmp_html), str(tmp_png))
                img_base64 = base64.b64encode(tmp_png.read_bytes()).decode("utf-8")

            gc.collect()
            return img_base64
        except Exception as e:
            raise RuntimeError(f"LineChart renders base64 failed.\nErorr: {str(e)}")

    def render_png(
        self,
        output_path: str = None,
        image_name: str = "chart.png",
        horizontal=False,
        is_area=False,
    ):
        try:
            output_dir = output_path or os.getcwd()
            os.makedirs(output_dir, exist_ok=True)
            image_path = os.path.join(output_dir, image_name)
            html_path = image_path.rsplit(".", 1)[0] + ".html"
            self._build_line_chart(
                horizontal=horizontal,
                for_image=True,
                render_path=html_path,
                is_area=is_area,
            )
            make_snapshot(snapshot, html_path, image_path)

            os.remove(html_path)
            del html_path
            gc.collect()

            return image_path
        except Exception as e:
            raise RuntimeError(f"LineChart renders PNG failed.\nError: {str(e)}")

    def _prepare_chart_data(self):
        try:
            self.set_default_axis()
            new_df = (
                self.data.groupby(self.chart_model.x_axis)[self.chart_model.y_axis]
                .sum()
                .reset_index()
            )

            if (
                isinstance(self.chart_model.x_axis, str)
                or len(self.chart_model.x_axis) == 1
            ):
                x_key = (
                    self.chart_model.x_axis[0]
                    if isinstance(self.chart_model.x_axis, list)
                    else self.chart_model.x_axis
                )
                categories = new_df[x_key].astype(str).to_list()
            else:
                categories = (
                    new_df[self.chart_model.x_axis]
                    .astype(str)
                    .agg(" - ".join, axis=1)
                    .to_list()
                )

            return new_df, categories
        except Exception as e:
            return pd.DataFrame(), []

    def _format_large_numbers(self, value):
        """Format large numbers with K/M/B suffixes"""
        if value >= 1000000000:
            return f"{(value / 1000000000):.1f}B"
        elif value >= 1000000:
            return f"{(value / 1000000):.1f}M"
        elif value >= 1000:
            return f"{(value / 1000):.1f}K"
        else:
            return str(value)

    def _format_data_for_display(self, df):
        """Format data values for display if K/M/B formatting is enabled"""
        if getattr(self.chart_model, "y_axis_format_large_numbers", True):
            # Create a copy of the data to avoid modifying the original
            formatted_df = df.copy()

            # Format y-axis columns
            for col in self.chart_model.y_axis:
                if col in formatted_df.columns:
                    formatted_df[col] = formatted_df[col].apply(
                        self._format_large_numbers
                    )

            return formatted_df
        return df

    def _create_yaxis_opts(self, for_image=False):
        """Helper function to create y-axis options without code duplication"""
        base_font_size = getattr(self.chart_model, "y_axis_font_size", 10)
        base_margin = getattr(self.chart_model, "y_axis_margin", 8)

        return opts.AxisOpts(
            is_show=self.chart_model.show_y_axis,
            axislabel_opts=opts.LabelOpts(
                is_show=getattr(self.chart_model, "show_y_label", True),
                font_size=max(base_font_size, 14) if for_image else base_font_size,
                margin=max(base_margin, 25) if for_image else base_margin,
                rotate=0 if for_image else None,
                formatter=(
                    JsCode(
                        "function(value){return value>=1000000000?(value/1000000000).toFixed(1)+'B':value>=1000000?(value/1000000).toFixed(1)+'M':value>=1000?(value/1000).toFixed(1)+'K':value}"
                    )
                    if getattr(self.chart_model, "y_axis_format_large_numbers", True)
                    else None
                ),
            ),
            splitline_opts=opts.SplitLineOpts(
                is_show=getattr(self.chart_model, "show_grid", False)
            ),
            axisline_opts=opts.AxisLineOpts(linestyle_opts=opts.LineStyleOpts(width=1)),
            axistick_opts=opts.AxisTickOpts(is_align_with_label=True),
            min_=0,
            max_=None,
        )

    def _build_line_chart(
        self, horizontal=False, for_image=False, render_path: str = None, is_area=False
    ) -> Line:
        # When rendering to PNG (headless snapshot), use fixed pixel size for crisp output.
        # Control output size via ChartModel.size.width/height.
        if for_image:
            chart_width = f"{getattr(self.chart_model.size, 'width', 1680)}px"
            chart_height = f"{getattr(self.chart_model.size, 'height', 720)}px"
        else:
            chart_width = "100%"
            chart_height = f"{self.chart_model.size.height}px"

        line = Line(
            init_opts=opts.InitOpts(
                width=chart_width,
                height=chart_height,
                animation_opts=(
                    opts.AnimationOpts(animation=False)
                    if for_image
                    else opts.AnimationOpts()
                ),
            )
        )
        new_df, categories = self._prepare_chart_data()

        line.add_xaxis(categories)

        # Common yaxis options
        yaxis_common_opts = {
            "is_symbol_show": False,
            "symbol_size": 8,
            "is_hover_animation": True,
            "label_opts": opts.LabelOpts(is_show=False),
            "emphasis_opts": opts.EmphasisOpts(
                is_disabled=False,
                focus="series",
                linestyle_opts=opts.LineStyleOpts(width=2, opacity=1),
            ),
        }

        # Add area style if is_area is True
        if is_area:
            yaxis_common_opts["areastyle_opts"] = opts.AreaStyleOpts(opacity=0.3)
            yaxis_common_opts["linestyle_opts"] = opts.LineStyleOpts(width=2)
            # Update emphasis for area chart
            yaxis_common_opts["emphasis_opts"] = opts.EmphasisOpts(
                is_disabled=False,
                focus="series",
                linestyle_opts=opts.LineStyleOpts(width=2, opacity=1),
                areastyle_opts=opts.AreaStyleOpts(opacity=0.5),
            )

        for column in self.chart_model.y_axis:
            line.add_yaxis(column, new_df[column].to_list(), **yaxis_common_opts)

        if horizontal:
            line.reversal_axis()

        # dùng helper từ class cha
        opts_dict = self.get_common_global_opts(
            include_axis=False,  # Don't include axis from base to avoid formatter override
            include_datazoom=not for_image,
            include_toolbox=not for_image,
        )

        # Add axis options manually to ensure our formatter is used
        opts_dict["xaxis_opts"] = opts.AxisOpts(
            is_show=self.chart_model.show_x_axis,
            axislabel_opts=opts.LabelOpts(
                is_show=getattr(self.chart_model, "show_x_label", True)
            ),
            splitline_opts=opts.SplitLineOpts(
                is_show=getattr(self.chart_model, "show_grid", False)
            ),
        )

        # Add y-axis with our custom formatter using helper function
        opts_dict["yaxis_opts"] = self._create_yaxis_opts(for_image=for_image)

        if for_image:
            opts_dict["datazoom_opts"] = [
                opts.DataZoomOpts(
                    type_="inside", range_start=0, range_end=100, is_show=False
                )
            ]

        line.set_global_opts(**opts_dict)
        line.set_colors(self.colors)

        if for_image and render_path:
            line.render(render_path)

        self.cleanup(new_df, categories, opts_dict)
        return line
