from flask_smorest import abort

from backend.extensions import db
from backend.modules.analytics.infrastructure.models import ChartLibraryConfig
from backend.modules.builder.infrastructure.models import SysChart, SysDashboard


class AnalyticsCommandHandler:
    def handle_create_chart(self, cmd):
        chart = SysChart(
            title=cmd.title,
            library=cmd.library,
            chart_type=cmd.chart_type,
            modelId=cmd.modelId,
            x_axis=cmd.x_axis,
            y_axis=cmd.y_axis,
            aggregation=cmd.aggregation,
            filters=cmd.filters,
            filters_config=cmd.filters_config,
            library_options=cmd.library_options
        )
        db.session.add(chart)
        db.session.commit()
        return chart

    def handle_update_chart(self, cmd):
        chart = db.session.get(SysChart, cmd.chart_id)
        if not chart:
            abort(404, message="Chart not found.")
        for key, value in cmd.data.items():
            if hasattr(chart, key):
                setattr(chart, key, value)
        db.session.commit()
        return chart

    def handle_delete_chart(self, cmd):
        chart = db.session.get(SysChart, cmd.chart_id)
        if not chart:
            abort(404, message="Chart not found.")
        db.session.delete(chart)
        db.session.commit()
        return True

    def handle_create_dashboard(self, cmd):
        dashboard = SysDashboard(
            title=cmd.title,
            description=cmd.description,
            layout=cmd.layout,
            is_public=cmd.is_public,
            refresh_interval=cmd.refresh_interval,
            default_library=cmd.default_library,
            created_by=cmd.created_by
        )
        db.session.add(dashboard)
        db.session.commit()
        return dashboard

    def handle_update_dashboard(self, cmd):
        dashboard = db.session.get(SysDashboard, cmd.dashboard_id)
        if not dashboard:
            abort(404, message="Dashboard not found.")
        for key, value in cmd.data.items():
            if hasattr(dashboard, key):
                setattr(dashboard, key, value)
        db.session.commit()
        return dashboard

    def handle_delete_dashboard(self, cmd):
        dashboard = db.session.get(SysDashboard, cmd.dashboard_id)
        if not dashboard:
            abort(404, message="Dashboard not found.")
        db.session.delete(dashboard)
        db.session.commit()
        return True

    def handle(self, command, cmd_dict):
        """Dispatch command to the appropriate handler method."""
        handlers = {
            "ListChartLibraries": self._handle_list_chart_libraries,
            "CreateChartLibrary": self._handle_create_chart_library,
            "GetChartLibrary": self._handle_get_chart_library,
            "UpdateChartLibrary": self._handle_update_chart_library,
            "DeleteChartLibrary": self._handle_delete_chart_library,
            "ListCharts": self._handle_list_charts,
            "CreateChart": self.handle_create_chart,
            "GetChart": self._handle_get_chart,
            "UpdateChart": self.handle_update_chart,
            "DeleteChart": self.handle_delete_chart,
            "ListDashboards": self._handle_list_dashboards,
            "CreateDashboard": self.handle_create_dashboard,
            "GetDashboard": self._handle_get_dashboard,
            "UpdateDashboard": self.handle_update_dashboard,
            "DeleteDashboard": self.handle_delete_dashboard,
        }
        handler = handlers.get(command)
        if handler:
            return handler(cmd_dict)
        raise ValueError(f"Unknown command: {command}")

    def _handle_list_chart_libraries(self, cmd_dict):
        items = ChartLibraryConfig.query.all()
        return {"success": True, "data": {"items": [{"library_name": c.library_name, "is_default": c.is_default, "is_active": c.is_active, "options": c.options} for c in items]}}

    def _handle_create_chart_library(self, cmd_dict):
        library_name = cmd_dict.get("library_name")
        is_default = cmd_dict.get("is_default", False)
        is_active = cmd_dict.get("is_active", True)
        options = cmd_dict.get("options", {})
        chart = ChartLibraryConfig(
            library_name=library_name,
            is_default=is_default,
            is_active=is_active,
            options=options
        )
        db.session.add(chart)
        db.session.commit()
        return {"success": True, "data": {"library_name": chart.library_name, "is_default": chart.is_default, "is_active": chart.is_active, "options": chart.options}}

    def _handle_get_chart_library(self, cmd_dict):
        entity_id = cmd_dict.get("entity_id")
        chart = ChartLibraryConfig.query.get(entity_id)
        if not chart:
            return {"success": False, "error": "Chart library not found"}
        return {"success": True, "data": {"library_name": chart.library_name, "is_default": chart.is_default, "is_active": chart.is_active, "options": chart.options}}

    def _handle_update_chart_library(self, cmd_dict):
        entity_id = cmd_dict.get("entity_id")
        chart = ChartLibraryConfig.query.get(entity_id)
        if not chart:
            return {"success": False, "error": "Chart library not found"}
        library_name = cmd_dict.get("library_name", chart.library_name)
        is_default = cmd_dict.get("is_default", chart.is_default)
        is_active = cmd_dict.get("is_active", chart.is_active)
        options = cmd_dict.get("options", chart.options)
        chart.library_name = library_name
        chart.is_default = is_default
        chart.is_active = is_active
        chart.options = options
        db.session.commit()
        return {"success": True, "data": {"library_name": chart.library_name, "is_default": chart.is_default, "is_active": chart.is_active, "options": chart.options}}

    def _handle_delete_chart_library(self, cmd_dict):
        entity_id = cmd_dict.get("entity_id")
        chart = ChartLibraryConfig.query.get(entity_id)
        if not chart:
            return {"success": False, "error": "Chart library not found"}
        db.session.delete(chart)
        db.session.commit()
        return {"success": True}

    def _handle_list_charts(self, cmd_dict):
        charts = SysChart.query.all()
        return {"success": True, "data": {"items": [{"chart_id": c.chart_id, "title": c.title, "library": c.library, "chart_type": c.chart_type} for c in charts]}}

    def _handle_get_chart(self, cmd_dict):
        entity_id = cmd_dict.get("entity_id")
        chart = db.session.get(SysChart, entity_id)
        if not chart:
            return {"success": False, "error": "Chart not found"}
        return {"success": True, "data": {"chart_id": chart.chart_id, "title": chart.title, "library": chart.library, "chart_type": chart.chart_type, "modelId": chart.modelId, "x_axis": chart.x_axis, "y_axis": chart.y_axis, "aggregation": chart.aggregation}}

    def _handle_list_dashboards(self, cmd_dict):
        dashboards = SysDashboard.query.all()
        return {"success": True, "data": {"items": [{"dashboard_id": d.dashboard_id, "title": d.title} for d in dashboards]}}

    def _handle_get_dashboard(self, cmd_dict):
        entity_id = cmd_dict.get("entity_id")
        dashboard = db.session.get(SysDashboard, entity_id)
        if not dashboard:
            return {"success": False, "error": "Dashboard not found"}
        return {"success": True, "data": {"dashboard_id": dashboard.dashboard_id, "title": dashboard.title, "description": dashboard.description}}
