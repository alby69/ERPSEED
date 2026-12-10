"""Builder module package.

Persistence models live in ``models.py`` (blocks/components/archetypes) and
``infrastructure/models.py`` (system metadata such as ``SysModel``). The route
blueprints live in ``api.py`` and ``sys_api.py``. This package intentionally
stays import-light so that persistence models can be imported without pulling
in services or blueprints.
"""
