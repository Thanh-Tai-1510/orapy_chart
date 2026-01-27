from pyecharts.charts import Bar, Line
from pyecharts import options as opts
from pyecharts.render import make_snapshot
from snapshot_selenium import snapshot
from chart.models.responses.assess_growth import GrowthPredictionResponse
from chart.models.assess import AssessModel 
import os
import tempfile
from pathlib import Path


class AssessChart:
    """
    Render biểu đồ cho dữ liệu AssessModel & GrowthPredictionResponse
    sử dụng pyecharts + snapshot-selenium.
    """

    def __init__(self, assess_model=None, growth_prediction=None):
        self.assess_model = assess_model
        self.growth_prediction = growth_prediction

    # ============================
    # Render bar chart (AssessModel)
    # ============================
    def render_assess_model_png(self, filepath: str):
        """Render Bar chart từ AssessModel"""
        chart = Bar(init_opts=opts.InitOpts(width="900px", height="500px"))

        # Lấy dữ liệu từ assess_type
        try:
            items = self.assess_model.assess_type or []
        except Exception:
            items = []

        if items:
            labels = []
            values = []
            for t in items:
                label = getattr(t, 'METRIC', None) or getattr(t, 'INSTANCE_NAME', None) or "item"
                val = getattr(t, 'VALUE', None)
                try:
                    val = float(val)
                except Exception:
                    continue
                labels.append(label)
                values.append(val)

            chart.add_xaxis(labels)
            chart.add_yaxis("Value", values)
            chart.set_global_opts(
                title_opts=opts.TitleOpts(title="Assessment Overview"),
                yaxis_opts=opts.AxisOpts(name="Value"),
            )
        else:
            chart.add_xaxis(["No data"])
            chart.add_yaxis("Value", [0])
            chart.set_global_opts(title_opts=opts.TitleOpts(title="No data"))

        # Render PNG without polluting current working directory
        with tempfile.TemporaryDirectory(prefix="orapy_chart_") as tmpdir:
            tmp_html = Path(tmpdir) / "assess.html"
            chart.render(str(tmp_html))
            make_snapshot(snapshot, str(tmp_html), filepath)

    # ============================
    # Render line chart (GrowthPrediction)
    # ============================
    def render_growth_prediction_png(self, filepath: str):
        """Render biểu đồ dự đoán tăng trưởng DB (Bar chart giống hình mẫu)"""
        if not self.growth_prediction or not self.growth_prediction.predictions:
            # fallback bar chart "No data"
            fallback = Bar(init_opts=opts.InitOpts(width="900px", height="500px"))
            fallback.add_xaxis(["No data"]).add_yaxis("DB Size (MB)", [0])
            fallback.set_global_opts(title_opts=opts.TitleOpts(title="No growth prediction"))
            with tempfile.TemporaryDirectory(prefix="orapy_chart_") as tmpdir:
                tmp_html = Path(tmpdir) / "growth.html"
                fallback.render(str(tmp_html))
                make_snapshot(snapshot, str(tmp_html), filepath)
            return

        # predictions là dict {'1 day': ['2025-10-10', 35.3633], ...}
        preds = self.growth_prediction.get_predictions_list()
        x_data = [p['period'] for p in preds]
        y_data = [round(p['size'], 3) for p in preds]

        chart = (
            Bar(init_opts=opts.InitOpts(width="900px", height="500px"))
            .add_xaxis(x_data)
            .add_yaxis(
                "Predicted Database Size (MB)",
                y_data,
                label_opts=opts.LabelOpts(is_show=True, position="top", formatter="{c} MB"),
                itemstyle_opts=opts.ItemStyleOpts(color="#3398DB"),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Database Growth Prediction"),
                yaxis_opts=opts.AxisOpts(name="Size (MB)"),
                tooltip_opts=opts.TooltipOpts(trigger="axis"),
            )
        )

        # Render PNG without polluting current working directory
        with tempfile.TemporaryDirectory(prefix="orapy_chart_") as tmpdir:
            tmp_html = Path(tmpdir) / "growth.html"
            chart.render(str(tmp_html))
            make_snapshot(snapshot, str(tmp_html), filepath)
