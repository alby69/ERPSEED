from dataclasses import dataclass
from typing import Any


@dataclass
class CreateChartCommand:
    title: str
    library: str
    chart_type: str
    modelId: int
    x_axis: str
    y_axis: str
    aggregation: str
    filters: str | None = None
    filters_config: dict | None = None
    library_options: dict | None = None

@dataclass
class UpdateChartCommand:
    chart_id: int
    data: dict[str, Any]

@dataclass
class DeleteChartCommand:
    chart_id: int

@dataclass
class CreateDashboardCommand:
    title: str
    description: str | None = None
    layout: str | None = None
    is_public: bool = False
    refresh_interval: int = 0
    default_library: str | None = None
    created_by: int | None = None

@dataclass
class UpdateDashboardCommand:
    dashboard_id: int
    data: dict[str, Any]

@dataclass
class DeleteDashboardCommand:
    dashboard_id: int
