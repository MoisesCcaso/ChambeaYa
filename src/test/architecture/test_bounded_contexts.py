"""Architecture rules: Client (views) -> REST API -> modular monolith (strategic DDD).

Each context lives in its own package with controllers/application/domain/infrastructure
layers and publishes an ``api.py`` facade, the only way other contexts reach it. The client
is a separate app that talks to the API over HTTP. The test parses every module (including
imports inside functions) and fails if a dependency rule is broken, so the module boundaries
stay real and not just folders.
"""

import ast
from pathlib import Path

import pytest

MAIN = Path(__file__).resolve().parents[2] / "main"
CONTEXTS = ("identity", "profiles", "recruitment", "matching", "internships", "certification", "notifications")
FRAMEWORKS = ("flask", "flask_wtf", "flask_sqlalchemy", "flask_migrate", "sqlalchemy", "werkzeug")
BACKEND = CONTEXTS + ("bootstrap", "shared", "config", "run")


def imported_modules(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            yield node.module


def modules_of(package):
    return sorted((MAIN / package).rglob("*.py"))


def rel(path):
    return path.relative_to(MAIN).as_posix()


@pytest.mark.parametrize("context", CONTEXTS)
def test_context_only_uses_other_contexts_through_their_api(context):
    violations = []
    for path in modules_of(context):
        for module in imported_modules(path):
            top = module.split(".")[0]
            if top in CONTEXTS and top != context and module != f"{top}.api":
                violations.append(f"{rel(path)} -> {module}")
            if top == "bootstrap":  # bootstrap wires the contexts; they never depend on it (A9)
                violations.append(f"{rel(path)} -> {module}")
    assert violations == [], "imports that cross a context boundary:\n" + "\n".join(violations)


@pytest.mark.parametrize("context", CONTEXTS)
def test_domain_layer_is_independent_of_outer_layers_and_frameworks(context):
    violations = []
    for path in modules_of(f"{context}/domain"):
        for module in imported_modules(path):
            parts = module.split(".")
            if parts[0] in FRAMEWORKS or (
                parts[0] == context and len(parts) > 1 and parts[1] in ("application", "infrastructure", "controllers")
            ):
                violations.append(f"{rel(path)} -> {module}")
            if parts[0] in CONTEXTS and parts[0] != context:  # A2: not even another context's api
                violations.append(f"{rel(path)} -> {module}")
    assert violations == [], "the domain must not depend on outer layers or other contexts:\n" + "\n".join(violations)


def table_owners():
    """Owner context of every table, deduced from the package of its ORM model (README §5.4)."""
    import bootstrap.models  # noqa: F401  (registers every model in the metadata)
    from shared.database import db

    return {
        mapper.local_table.name: mapper.class_.__module__.split(".")[0]
        for mapper in db.Model.registry.mappers
    }


def test_every_table_belongs_to_exactly_one_context():
    from shared.database import db

    owners = table_owners()
    assert set(owners.values()) <= set(CONTEXTS), owners
    assert set(owners) == set(db.metadata.tables), "every table needs an ORM model inside a context"


def test_foreign_keys_never_cross_a_context_boundary():
    """A5: other contexts are referenced by plain ID; only FKs inside one context remain."""
    from shared.database import db

    owners = table_owners()
    violations = [
        f"{table.name}.{fk.parent.name} -> {fk.column.table.name} ({owners[table.name]} -> {owners[fk.column.table.name]})"
        for table in db.metadata.tables.values()
        for fk in table.foreign_keys
        if owners[table.name] != owners[fk.column.table.name]
    ]
    assert violations == [], "foreign keys across contexts:\n" + "\n".join(violations)


def test_orm_relationships_never_cross_a_context_boundary():
    """A6: a context never navigates (or cascades into) another context's models."""
    import bootstrap.models  # noqa: F401
    from shared.database import db

    violations = [
        f"{mapper.class_.__name__}.{relation.key} -> {relation.mapper.class_.__name__}"
        for mapper in db.Model.registry.mappers
        for relation in mapper.relationships
        if mapper.class_.__module__.split(".")[0] != relation.mapper.class_.__module__.split(".")[0]
    ]
    assert violations == [], "relationship() across contexts:\n" + "\n".join(violations)


def test_shared_kernel_does_not_depend_on_contexts_or_bootstrap():
    violations = [
        f"{rel(path)} -> {module}"
        for path in modules_of("shared")
        for module in imported_modules(path)
        if module.split(".")[0] in CONTEXTS + ("bootstrap",)
    ]
    assert violations == [], "\n".join(violations)


def test_every_context_has_the_same_layered_layout():
    for context in CONTEXTS:
        layers = {p.name for p in (MAIN / context).iterdir() if p.is_dir() and p.name != "__pycache__"}
        assert {"domain", "application", "infrastructure", "controllers"} <= layers, context
        assert "presentation" not in layers, f"{context}/presentation/ was renamed to controllers/"


def test_no_technical_layer_packages_remain_at_the_top_level():
    for legacy in ("application", "domain", "infrastructure", "frameworks"):
        assert not (MAIN / legacy).exists(), f"src/main/{legacy}/ should not exist"


def container_getter_owners():
    """Maps each DependencyContainer.get_* to the context of the classes it builds."""
    tree = ast.parse((MAIN / "bootstrap" / "dependencies.py").read_text(encoding="utf-8"))
    name_context = {
        alias.asname or alias.name: node.module.split(".")[0]
        for node in tree.body
        if isinstance(node, ast.ImportFrom) and node.module and node.module.split(".")[0] in CONTEXTS
        for alias in node.names
    }
    container = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "DependencyContainer")
    owners = {}
    for method in container.body:
        if isinstance(method, ast.FunctionDef) and method.name.startswith("get_"):
            used = {name_context[n.id] for n in ast.walk(method) if isinstance(n, ast.Name) and n.id in name_context}
            assert len(used) == 1, f"{method.name} builds classes of {used or 'no context'}"
            owners[method.name] = used.pop()
    return owners


@pytest.mark.parametrize("context", CONTEXTS)
def test_controllers_only_use_their_own_getters_or_public_apis(context):
    owners = container_getter_owners()
    violations = []
    for path in modules_of(f"{context}/controllers"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id == "container"
                and node.attr.startswith("get_")
                and not node.attr.endswith("_api")
                and owners.get(node.attr) != context
            ):
                violations.append(f"{rel(path)}:{node.lineno} -> container.{node.attr}() of {owners.get(node.attr)}")
    assert violations == [], "use the other context's get_*_api() facade:\n" + "\n".join(violations)


def test_container_wires_services_with_facades_of_other_contexts():
    from bootstrap.app import create_app
    from bootstrap.dependencies import DependencyContainer

    container = DependencyContainer()
    violations = []
    with create_app("testing").app_context():
        for getter in sorted(n for n in dir(container) if n.startswith("get_") and n.endswith("_service")):
            service = getattr(container, getter)()
            own = type(service).__module__.split(".")[0]
            for attribute, value in vars(service).items():
                dependency_context = type(value).__module__.split(".")[0]
                if dependency_context in CONTEXTS and dependency_context != own and not type(value).__name__.endswith("Api"):
                    violations.append(f"{getter}: {attribute} is {type(value).__name__} from {dependency_context}")
    assert violations == [], "cross-context dependencies must be *Api facades:\n" + "\n".join(violations)


def test_client_and_backend_do_not_import_each_other():
    violations = [
        f"{rel(path)} -> {module}"
        for path in modules_of("client")
        for module in imported_modules(path)
        if module.split(".")[0] in BACKEND
    ]
    violations += [
        f"{rel(path)} -> {module}"
        for package in CONTEXTS + ("bootstrap", "shared")
        for path in modules_of(package)
        for module in imported_modules(path)
        if module.split(".")[0] == "client"
    ]
    violations += [f"{rel(p)} -> {m}" for p in (MAIN / "config.py", MAIN / "run.py") for m in imported_modules(p) if m.split(".")[0] == "client"]
    assert violations == [], "client and API only talk over HTTP:\n" + "\n".join(violations)


def test_views_and_assets_live_only_in_the_client():
    for folder in ("templates", "static"):
        assert not (MAIN / "bootstrap" / folder).exists(), f"bootstrap/{folder}/ belongs to the client"
        assert (MAIN / "client" / folder).is_dir(), f"client/{folder}/ is missing"


def test_controllers_do_not_call_profiles_or_notifications_apis():
    forbidden_calls = ("get_profiles_api", "get_notifications_api")
    violations = []
    for context in CONTEXTS:
        for path in modules_of(f"{context}/controllers"):
            source = path.read_text(encoding="utf-8")
            for call_name in forbidden_calls:
                if call_name in source:
                    violations.append(f"{rel(path)} calls {call_name}()")
    assert violations == [], "controllers must not orchestrate other contexts:\n" + "\n".join(violations)


def test_no_silent_except_exception_pass():
    violations = []
    for path in sorted(MAIN.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.ExceptHandler)
                and isinstance(node.type, ast.Name)
                and node.type.id == "Exception"
                and len(node.body) == 1
                and isinstance(node.body[0], ast.Pass)
            ):
                violations.append(f"{rel(path)}:{node.lineno}")
    assert violations == [], "never silence exceptions with except Exception: pass:\n" + "\n".join(violations)


def test_controllers_do_not_call_repositories():
    import re

    violations = []
    for context in CONTEXTS:
        for path in modules_of(f"{context}/controllers"):
            source = path.read_text(encoding="utf-8")
            matches = re.findall(r"get_[a-z_]+_repository\s*\(", source)
            for match in matches:
                violations.append(f"{rel(path)} calls {match})")
    assert violations == [], "controllers must not access repositories directly:\n" + "\n".join(violations)


def context_dependency_graph():
    """Edges context -> context from imports and from the services the container wires."""
    from bootstrap.app import create_app
    from bootstrap.dependencies import DependencyContainer

    graph = {context: set() for context in CONTEXTS}
    for context in CONTEXTS:
        for path in modules_of(context):
            for module in imported_modules(path):
                top = module.split(".")[0]
                if top in CONTEXTS and top != context:
                    graph[context].add(top)

    container = DependencyContainer()
    with create_app("testing").app_context():
        for getter in sorted(n for n in dir(container) if n.startswith("get_") and n.endswith("_service")):
            service = getattr(container, getter)()
            own = type(service).__module__.split(".")[0]
            for value in vars(service).values():
                dependency = type(value).__module__.split(".")[0]
                if dependency in CONTEXTS and dependency != own:
                    graph[own].add(dependency)
    return graph


def find_cycles(graph):
    cycles = []

    def visit(node, path):
        for neighbour in sorted(graph[node]):
            if neighbour in path:
                cycles.append(" -> ".join(path[path.index(neighbour):] + [neighbour]))
            else:
                visit(neighbour, path + [neighbour])

    for start in sorted(graph):
        visit(start, [start])
    return sorted(set(cycles))


def test_find_cycles_detects_a_cycle():
    assert find_cycles({"a": {"b"}, "b": {"a"}, "c": set()}) == ["a -> b -> a", "b -> a -> b"]
    assert find_cycles({"a": {"b"}, "b": {"c"}, "c": set()}) == []


def test_contexts_do_not_depend_on_each_other_in_a_cycle():
    """A1: recruitment and internships used to depend on each other (acyclic dependencies)."""
    assert find_cycles(context_dependency_graph()) == []
