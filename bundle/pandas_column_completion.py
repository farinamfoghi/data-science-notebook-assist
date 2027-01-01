"""Complete column labels and chart categories in the local Jupyter kernel."""
import ast
import io
import inspect
import re
import sys
import textwrap
import tokenize
from functools import lru_cache
from importlib import import_module



_MARKER = "__farinam_ipython_column_cursor_794a__"
_CLOSE = {"(": ")", "[": "]", "{": "}"}
_COLUMN_KEYWORDS = {
    "sort_values": {"by"},
    "groupby": {"by"},
    "drop": {"columns"},
    "dropna": {"subset"},
    "drop_duplicates": {"subset"},
    "duplicated": {"subset"},
    "rename": {"columns"},
    "merge": {"on", "left_on", "right_on"},
    "merge_ordered": {"on", "left_on", "right_on", "left_by", "right_by"},
    "merge_asof": {"on", "left_on", "right_on", "by", "left_by", "right_by"},
    "join": {"on"},
    "query": {"expr"},
    "eval": {"expr"},
    "pivot": {"index", "columns", "values"},
    "pivot_table": {"index", "columns", "values"},
    "melt": {"id_vars", "value_vars"},
    "wide_to_long": {"i"},
    "resample": {"on"},
    "set_index": {"keys"},
    "filter": {"items"},
    "explode": {"column"},
    "nlargest": {"columns"},
    "nsmallest": {"columns"},
    "value_counts": {"subset"},
    "reindex": {"columns"},
    "hist": {"column", "by"},
    "boxplot": {"column", "by"},
    "get_dummies": {"columns"},
    "astype": {"dtype"},
    "fillna": {"value"},
}
_POSITIONAL_COLUMNS = {
    "sort_values": "by", "groupby": "by", "query": "expr", "eval": "expr",
    "drop_duplicates": "subset", "duplicated": "subset",
    "set_index": "keys", "filter": "items", "explode": "column", "value_counts": "subset",
    "hist": "column", "boxplot": "column", "astype": "dtype", "fillna": "value",
}
_MODULE_TABLE_FUNCTIONS = {
    "merge", "merge_ordered", "merge_asof", "pivot", "pivot_table", "melt", "wide_to_long", "get_dummies",
}
_COLUMN_MAPPINGS = {"rename", "astype", "fillna"}
_RESHAPE_POSITIONAL_COLUMNS = {
    "pivot_table": {0: "values", 1: "index", 2: "columns"},
    "melt": {0: "id_vars", 1: "value_vars"},
    "wide_to_long": {1: "i"},
}


_PLOTLY_COLUMNS = frozenset({
    "x", "y", "z", "r", "theta", "a", "b", "c", "color", "size", "symbol", "text",
    "hover_name", "hover_data", "facet_row", "facet_col", "animation_frame", "animation_group",
    "line_group", "line_dash", "names", "values", "lat", "lon", "locations", "dimensions",
    "path", "ids", "parents", "base", "pattern_shape", "custom_data", "error_x", "error_y",
    "error_x_minus", "error_y_minus", "x_start", "x_end",
})
_SEABORN_COLUMNS = frozenset({
    "x", "y", "hue", "size", "style", "row", "col", "weights", "units", "vars", "x_vars",
    "y_vars", "x_partial", "y_partial",
})
_SEABORN_ORDER_AXES = {
    "hue_order": "hue", "row_order": "row", "col_order": "col",
    "style_order": "style", "size_order": "size",
}
_OBJECT_COLUMNS = frozenset({"x", "y", "color", "alpha", "fill", "size", "marker", "pointsize",
                            "linewidth", "linestyle", "group", "xmin", "xmax", "ymin", "ymax"})
_MATPLOTLIB_COLUMNS = {
    "plot": ({"x", "y"}, 2), "scatter": ({"x", "y", "s", "c"}, 2),
    "bar": ({"x", "height", "width", "bottom"}, 2), "barh": ({"y", "width", "height", "left"}, 2),
    "hist": ({"x", "weights"}, 1), "hist2d": ({"x", "y", "weights"}, 2),
    "step": ({"x", "y"}, 2), "fill_between": ({"x", "y1", "y2"}, 3),
    "fill_betweenx": ({"y", "x1", "x2"}, 3), "hexbin": ({"x", "y", "C"}, 3),
    "errorbar": ({"x", "y", "xerr", "yerr"}, 2), "stem": ({"x", "y"}, 2),
    "pie": ({"x", "labels", "explode"}, 1), "ecdf": ({"x", "weights"}, 1),
    "boxplot": ({"x", "tick_labels"}, 1), "violinplot": ({"dataset"}, 1),
}
_LAB_COLUMNS = {
    # Positional order matters for helpers that accept real column names.
    "show": ("data", "x", "y", "hue"),
    "flag_outliers": ("df", "col", "group_col", "id_col"),
    "boxplot_report": ("data", "value", "group"),
    "style_table": ("df", None, "fmt", "bar_cols"),
    "dumbbell": ("data", "y", "left", "right"),
    "pareto": ("data", "x", "y"),
    "waterfall": ("data", "x", "y"),
    "funnel": ("data", "stage", "value"),
    "bullet": ("data", "label", "actual", "target"),
    "control": ("data", "x", "y"),
    "hint": ("query",),
    "clean_pairplot": ("df", "vars", "hue"),
}
_LAB_EXTRA_COLUMNS = {"boxplot_report": {"hue", "id_col"}, "hint": {"x", "y", "hue"}}
_LAB_COLOR_KEYS = {"color", "bar_color", "point_color", "line_color", "box_color"}
_LAB_GROUP_KEYS = _LAB_COLOR_KEYS | {"focus", "show_marker", "x_marker", "y_marker"}
_LAB_COMPOUND_KEYS = _LAB_GROUP_KEYS | {"palette", "order", "hue_order", "bar_cols", "fmt", "horiz_line", "vert_line", "ref"}
_LAB_BARE_ELEMENT = re.compile(r"(?:[\[{,:])\s*([^\W\d]\w*|)$")
_LAB_PLAIN_COLORS = ("green", "red", "blue", "orange", "purple", "teal", "gold", "pink", "grey", "gray")
_LAB_COLOR_VALUES = (*_LAB_PLAIN_COLORS, "good", "bad", "up", "down", "warn")
_PLOTLY_SPANS = {"add_hrect", "add_vrect"}
_PLOTLY_SPAN_COLORS = {"fillcolor", "line_color"}
_MATPLOTLIB_SPANS = {"axhspan", "axvspan"}
_MATPLOTLIB_SPAN_COLORS = {"facecolor", "edgecolor", "color"}

_LAB_MARK_TOKENS = ("name", "value", "x", "y")

_BARE_CHART_VALUE = re.compile(r"(?:^|[(,])\s*([A-Za-z_]\w*)\s*=\s*([^\W\d]\w*|)$")
_CHART_COLUMN_KEYS = _PLOTLY_COLUMNS | _SEABORN_COLUMNS | _OBJECT_COLUMNS | {
    "id_col", "group", "group_col", "bar_cols", "left", "right", "value",
} | _PLOTLY_SPAN_COLORS | _MATPLOTLIB_SPAN_COLORS | frozenset(
    key for keys, _ in _MATPLOTLIB_COLUMNS.values() for key in keys
)
_LAB_BARE_COLUMN_KEYS = {"stage", "label", "actual", "target"}



def _tokens(text):
    stream = tokenize.generate_tokens(io.StringIO(text).readline)
    try:
        yield from stream
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return


def _probe(source, following=""):
    """Replace the open string with a marker and close incomplete delimiters."""
    lines = source.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    for quote in ('"', "'"):
        stack = []
        statement_start = 0
        for token in _tokens(source + quote):
            if token.type == tokenize.NEWLINE and token.end[0] < len(offsets):
                statement_start = offsets[token.end[0]]
            elif token.type == tokenize.OP:
                if token.string in _CLOSE:
                    stack.append(_CLOSE[token.string])
                elif token.string in _CLOSE.values():
                    if not stack or stack.pop() != token.string:
                        break
            elif token.type == tokenize.STRING and token.string.startswith(quote):
                end = offsets[token.end[0] - 1] + token.end[1]
                if end != len(source) + 1 or token.start[0] != token.end[0]:
                    continue
                start = offsets[token.start[0] - 1] + token.start[1]
                fragment = source[start + 1:]
                prefix = source[statement_start:start] + repr(_MARKER)
                suffix = "".join(reversed(stack))
                if following:
                    quote_end = re.match(r"(?:[^" + re.escape(quote) + r"\\\n]|\\.)*" + re.escape(quote), following)
                    if quote_end:
                        try:
                            rest = following[quote_end.end():]
                            actual = ast.parse(textwrap.dedent(prefix + rest).lstrip())
                            if stack and stack[-1] == "}" and any(
                                isinstance(node, ast.Set) and any(
                                    isinstance(elt, ast.Constant) and elt.value == _MARKER for elt in node.elts)
                                for node in ast.walk(actual)
                            ):
                                actual = ast.parse(textwrap.dedent(prefix + ": None" + rest).lstrip())
                            return actual, fragment, quote
                        except SyntaxError:
                            pass
                # Prefer a dictionary key or the first element of a tuple when only its opener exists.
                if stack and stack[-1] == "}":
                    variants = (": None", "")
                elif stack and stack[-1] == ")" and source[statement_start:start].rstrip().endswith("("):
                    variants = (",", "")
                else:
                    variants = ("",)
                for middle in variants:
                    try:
                        tree = ast.parse(textwrap.dedent(prefix + middle + suffix).lstrip())
                        return tree, fragment, quote
                    except SyntaxError:
                        continue
                break
    return None


def _contains(parent, child):
    return any(node is child for node in ast.walk(parent))


def _named_frame(node, namespace, frame_type):
    # Do not evaluate user expressions or access a subclass's custom properties.
    while isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in {"head", "tail"}:
        node = node.func.value
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        if node.func.attr == "groupby":
            node = node.func.value
    if isinstance(node, ast.Name):
        value = namespace.get(node.id)
        if type(value) is frame_type:
            return value
    return None


def _named_columns(node, namespace, frame_type):
    frame = _named_frame(node, namespace, frame_type)
    if frame is not None:
        return [name for name in frame.columns if type(name) is str]
    return None


def _field_is_cursor(value, cursor, *, mapping=False):
    if isinstance(value, ast.Dict):
        return mapping and any(key is cursor for key in value.keys)
    if isinstance(value, (ast.List, ast.Tuple)):
        return any(item is cursor for item in value.elts)
    return value is cursor


def _module_pandas_call(node, namespace):
    pandas = sys.modules.get("pandas")
    if pandas is None:
        return None
    if isinstance(node.func, ast.Attribute):
        receiver = node.func.value
        if isinstance(receiver, ast.Name) and namespace.get(receiver.id) is pandas:
            return node.func.attr
    elif isinstance(node.func, ast.Name):
        function = namespace.get(node.func.id)
        return next((name for name in sorted(_MODULE_TABLE_FUNCTIONS)
                     if function is vars(pandas).get(name) and function is not None), None)
    return None


def _method_columns(node, cursor, namespace, frame_type):
    module_method = _module_pandas_call(node, namespace)
    if module_method is not None and module_method not in _MODULE_TABLE_FUNCTIONS:
        return None
    if module_method is None and not isinstance(node.func, ast.Attribute):
        return None
    method = module_method or node.func.attr
    keywords = {kw.arg: kw.value for kw in node.keywords if kw.arg is not None}
    is_merge = method in {"merge", "merge_ordered", "merge_asof"}
    if module_method:
        table_key = {
            "melt": "frame", "wide_to_long": "df",
        }.get(method, "left" if is_merge else "data")
        table = node.args[0] if node.args else keywords.get(table_key)
        positional = node.args[1:]
    else:
        table = node.func.value
        positional = node.args
        if isinstance(table, ast.Attribute) and table.attr == "plot":
            pandas = sys.modules["pandas"]
            accessor = getattr(pandas.DataFrame.plot, method, None)
            names = _declared_keywords(accessor) if callable(accessor) and not method.startswith("_") else set()
            if any(key in names and key in keywords and _field_is_cursor(keywords[key], cursor)
                   for key in ("x", "y", "by")):
                return _named_columns(table.value, namespace, frame_type), False
            return None
        if method == "plot":
            if any(key in keywords and _field_is_cursor(keywords[key], cursor) for key in ("x", "y")):
                return _named_columns(table, namespace, frame_type), False
            return None

    if method in {"agg", "aggregate"}:
        mapping = positional[0] if positional else keywords.get("func")
        selected = isinstance(mapping, ast.Dict) and _field_is_cursor(mapping, cursor, mapping=True)
        selected = selected or any(isinstance(value, ast.Tuple) and value.elts and value.elts[0] is cursor
                                   for key, value in keywords.items() if key != "func")
        return (_named_columns(table, namespace, frame_type), False) if selected else None
    if method not in _COLUMN_KEYWORDS:
        return None
    target = next((kw for kw in _COLUMN_KEYWORDS[method] if kw in keywords
                   and (method not in _COLUMN_MAPPINGS or isinstance(keywords[kw], ast.Dict))
                   and _field_is_cursor(keywords[kw], cursor, mapping=method in _COLUMN_MAPPINGS)), None)
    if target is None and method in _POSITIONAL_COLUMNS and positional:
        if (method not in _COLUMN_MAPPINGS or isinstance(positional[0], ast.Dict)) and (
            _field_is_cursor(positional[0], cursor, mapping=method in _COLUMN_MAPPINGS)
        ):
            target = _POSITIONAL_COLUMNS[method]
    if target is None:
        target = next((name for index, name in _RESHAPE_POSITIONAL_COLUMNS.get(method, {}).items()
                       if index < len(positional) and _field_is_cursor(positional[index], cursor)), None)
    axis = keywords.get("axis")
    if target is None and method in {"drop", "rename"} and isinstance(axis, ast.Constant) and (
        axis.value == "columns" or type(axis.value) is int and axis.value == 1
    ):
        mapping = method == "rename"
        value = positional[0] if positional else keywords.get("mapper" if mapping else "labels")
        if (not mapping or isinstance(value, ast.Dict)) and _field_is_cursor(value, cursor, mapping=mapping):
            target = "columns"
    if target is None and method in {"nlargest", "nsmallest"} and len(positional) > 1:
        if _field_is_cursor(positional[1], cursor):
            target = "columns"
    if target is None:
        return None
    left = _named_columns(table, namespace, frame_type)
    if not is_merge or target in {"left_on", "left_by"}:
        return left, method in {"query", "eval"}
    right_arg = positional[0] if positional else keywords.get("right")
    right = _named_columns(right_arg, namespace, frame_type)
    if target in {"right_on", "right_by"}:
        return right, False
    if left is None or right is None:
        return None
    shared = set(right)
    return [name for name in left if name in shared], False


@lru_cache(maxsize=256)
def _declared_keywords(function):
    try:
        return frozenset(inspect.signature(function).parameters)
    except (TypeError, ValueError):
        return frozenset()


def _category_order_labels(keywords, key, cursor, table, namespace, frame_type):
    order = keywords[key]
    if not isinstance(order, (ast.List, ast.Tuple)) or not _field_is_cursor(order, cursor):
        return None
    # A chained expression can change the rows. Only inspect a named table.
    frame = _named_frame(table, namespace, frame_type) if isinstance(table, ast.Name) else None
    if frame is None:
        return None
    positions = {}
    for index, name in enumerate(frame.columns):
        if type(name) is str:
            positions[name] = index if name not in positions else None
    pandas = sys.modules["pandas"]
    axes = {}
    for role in (*_SEABORN_ORDER_AXES.values(), "x", "y"):
        label = keywords.get(role)
        if isinstance(label, ast.Constant) and type(label.value) is str:
            index = positions.get(label.value)
            if index is not None:
                axes[role] = frame.iloc[:, index]
    if key == "order":
        orient = keywords.get("orient")
        if isinstance(orient, ast.Constant) and orient.value in ("x", "v", "y", "h"):
            axis = "x" if orient.value in ("x", "v") else "y"
        elif "x" not in keywords:
            axis = "y"
        elif "y" not in keywords:
            axis = "x"
        elif axes.get("x") is not None and axes.get("y") is not None:
            is_numeric = pandas.api.types.is_numeric_dtype
            axis = "y" if is_numeric(axes["x"]) and not is_numeric(axes["y"]) else "x"
        else:
            return None
    else:
        axis = _SEABORN_ORDER_AXES[key]
    column = axes.get(axis)
    if column is None:
        return None
    selected = {value.value for value in order.elts if isinstance(value, ast.Constant)
                and value is not cursor and type(value.value) is str}
    # A bounded scan keeps repeated completion requests cheap on large tables.
    values = column.cat.categories if isinstance(column.dtype, pandas.CategoricalDtype) else column
    return [value for value in values[:4096] if type(value) is str and value not in selected], False


def _lab_public_call(func, namespace, lab):
    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
        if namespace.get(func.value.id) is lab:
            return func.attr
    if isinstance(func, ast.Name):
        function = namespace.get(func.id)
        return next((name for name in _LAB_COLUMNS if function is not None
                     and vars(lab).get(name) is function), None)
    return None


def _selected_strings(entries, cursor):
    return {entry.value for entry in entries if isinstance(entry, ast.Constant)
            and entry is not cursor and type(entry.value) is str}


def _lab_bound_columns(name, node, keywords, cursor, namespace, frame_type):
    positional = _LAB_COLUMNS[name]
    args = {**{key: arg for key, arg in zip(positional, node.args) if key}, **keywords}
    for key in set(positional[1:]) | _LAB_EXTRA_COLUMNS.get(name, set()):
        if key in args and _field_is_cursor(args[key], cursor, mapping=key == "fmt"):
            frame = _named_frame(args.get(positional[0]), namespace, frame_type)
            if frame is None:
                return None, False
            argument = args[key]
            if key == "bar_cols":
                columns = frame.select_dtypes(include="number").columns
            else:
                columns = frame.columns
            siblings = argument.elts if isinstance(argument, (ast.List, ast.Tuple)) else \
                argument.keys if isinstance(argument, ast.Dict) else ()
            used = _selected_strings(siblings, cursor)
            return [column for column in columns if type(column) is str and column not in used], False
    if name == "boxplot_report" and any(_field_is_cursor(args.get(key), cursor) for key in ("order", "hue_order")):
        field = "hue" if _field_is_cursor(args.get("hue_order"), cursor) else "group"
        order = args["hue_order" if field == "hue" else "order"]
        labels = _lab_group_names(None, {"data": args.get("data"), field if field == "hue" else "x": args.get(field)},
                                  namespace, frame_type)
        used = _selected_strings(order.elts, cursor) if isinstance(order, (ast.List, ast.Tuple)) else set()
        return [label for label in labels if label not in used], False
    if name in {"dumbbell", "pareto", "show"}:
        controls = {key: args[key] for key in ("x", "y", "hue", "focus", "ref") if key in args}
        return _lab_controls(None, {**controls, "data": args.get(positional[0])}, cursor, namespace, frame_type, fragment="")
    return None


def _lab_parent_panels(chart):
    grid = sys.modules.get("farinam_lab.grid_api")
    if grid is not None and type(chart) is grid.ChartGrid:
        return chart._panels
    figure = sys.modules.get("matplotlib.figure")
    if figure is not None and type(chart) is figure.Figure:
        return chart.axes
    seaborn = sys.modules.get("seaborn.axisgrid")
    if seaborn is not None and type(chart) in (seaborn.FacetGrid, seaborn.PairGrid, seaborn.JointGrid):
        return chart.figure.axes
    return None


def _lab_panel_names(panel, kind, semantics):
    # Avoid gathering all rendered points from a large collection while typing.
    if kind in {"scatter", "categorical"}:
        offsets = (getattr(collection, "_offsets", None) for collection in panel.collections)
        if sum(len(points) for points in offsets if points is not None) > 4096:
            return []
    if kind in {"line", "point"} and sum(len(line.get_xdata()) for line in panel.lines) > 4096:
        return []
    if kind in {"bar", "count"} and sum(len(container) for container in panel.containers) > 4096:
        return []
    names = list(semantics.groups(panel, kind))
    if kind in {"bar", "count"}:
        names.extend(semantics.bar_hue_groups(panel)[0])
    return names


def _lab_shared_panel_names(panels, accessor_kind):
    """Grid defaults apply to each populated panel, so only offer common names."""
    axes = sys.modules.get("matplotlib.axes")
    if axes is None or len(panels) > 40 or (semantics := _lab_native_semantics()) is None:
        return []
    shared = None
    for panel in panels:
        if type(panel) is not axes.Axes:
            return []
        try:
            kind = semantics.infer(panel)
            if kind is None:
                continue
            names = _lab_panel_names(panel, accessor_kind or kind, semantics)
        except (AttributeError, TypeError, ValueError, IndexError):
            return []
        if shared is None:
            shared = names
        else:
            allowed = set(names)
            shared = [name for name in shared if name in allowed]
        if not shared:
            break
    return shared or []


@lru_cache(maxsize=1)
def _lab_native_semantics():
    # Matplotlib charts can already exist before the first Farinam Lab styling call.
    try:
        return import_module("farinam_lab.native_semantics")
    except ImportError:
        return None


def _lab_group_names(chart, keywords, namespace, frame_type):
    panels = _lab_parent_panels(chart)
    if panels is not None:
        kind = keywords.get("kind")
        return _lab_shared_panel_names(panels, kind.value if isinstance(kind, ast.Constant)
                                       and type(kind.value) is str else None)
    table = keywords.get("data")
    frame = _named_frame(table, namespace, frame_type) if isinstance(table, ast.Name) else None
    if frame is not None:
        names = []
        columns = list(frame.columns)
        for key in ("hue", "x", "y"):
            field = keywords.get(key)
            if isinstance(field, ast.Constant) and type(field.value) is str and columns.count(field.value) == 1:
                series = frame.iloc[:4096, columns.index(field.value)]
                labels = series.cat.categories if isinstance(series.dtype, sys.modules["pandas"].CategoricalDtype) else series
                names.extend(label for label in labels[:4096] if type(label) is str)
        if names:
            return names
    # Matplotlib's category units and legend retain the actual plotted names.
    axes_module = sys.modules.get("matplotlib.axes")
    if axes_module is not None and type(chart) is axes_module.Axes:
        semantics = _lab_native_semantics()
        if semantics is not None:
            try:
                requested = keywords.get("kind")
                kind = requested.value if isinstance(requested, ast.Constant) and type(requested.value) is str \
                    else semantics.infer(chart)
                actual = _lab_panel_names(chart, kind, semantics)
                if actual:
                    return actual
            except (AttributeError, TypeError, ValueError, IndexError):
                pass
        names = []
        category = sys.modules.get("matplotlib.category")
        if category is not None:
            for axis in (chart.xaxis, chart.yaxis):
                if type(axis.units) is category.UnitData:
                    names.extend(axis.units._mapping)
        names.extend(line.get_label() for line in chart.lines
                     if type(line.get_label()) is str and not line.get_label().startswith("_"))
        legend = chart.get_legend()
        if legend is not None:
            names.extend(label.get_text() for label in legend.get_texts())
        return [label for label in names if type(label) is str and label]
    plotly = sys.modules.get("plotly.graph_objs._figure")
    if plotly is not None and type(chart) is plotly.Figure:
        labels = []
        for trace in chart.data[:32]:
            if trace.name:
                labels.append(trace.name)
            for role in ("x", "y", "labels"):
                values = getattr(trace, role, None)
                if values is not None:
                    labels.extend(value for value in values[:256] if type(value) is str)
        return labels
    return []


def _lab_marker_tokens(chart, group):
    axes = sys.modules.get("matplotlib.axes")
    if axes is None or type(chart) is not axes.Axes:
        return _LAB_MARK_TOKENS
    groups = _lab_group_names(chart, {}, {}, None)
    if not isinstance(group, ast.Constant) or group.value not in groups:
        return _LAB_MARK_TOKENS
    numpy = sys.modules.get("numpy")
    if numpy is None:
        return _LAB_MARK_TOKENS
    lines = [line for line in chart.lines if line.get_label() == group.value]
    if len(lines) == 1:
        points = lines[0].get_xydata()
        if len(points) and numpy.isfinite(points).all():
            return (*_LAB_MARK_TOKENS, "max", "min", "mean", "median", "n", "delta")
    bars = [container.datavalues for container in chart.containers
            if type(container).__name__ == "BarContainer" and container.datavalues is not None]
    if bars:
        values = numpy.concatenate(bars)
        if len(values) and numpy.isfinite(values).all():
            fields = (*_LAB_MARK_TOKENS, "max", "min", "mean", "median")
            return (*fields, "pct") if values.min() >= 0 and values.sum() > 0 else fields
    return _LAB_MARK_TOKENS


def _lab_mapping_value(fragment, key, chart, group):
    if key == "show_marker":
        place = re.search(r"(?<!\{)\{([a-z_]*)$", fragment, re.I)
        if place:
            return [fragment[:place.start(1)] + name + "}" for name in _lab_marker_tokens(chart, group)]
    if key in _LAB_COLOR_KEYS | {"focus", "x_marker", "y_marker"}:
        return _LAB_COLOR_VALUES
    if key in {"horiz_line", "vert_line", "ref"}:
        return ("mean", "median")
    return None


_LAB_MARKER_SELECTORS = {
    "box": ("median", "q1", "q3", "lower whisker", "upper whisker", "outliers"),
    "bar": ("max", "min", "value"), "count": ("max", "min", "value"),
    "line": ("start", "end", "max", "min"), "point": ("start", "end", "max", "min"),
    "scatter": ("max", "min", "outliers"), "categorical": ("max", "min", "outliers"),
    "hist": ("peak",), "density": ("peak",), "heatmap": ("value",),
}
_LAB_MARKER_PAIRS = {
    "q1": "q3", "q3": "q1", "lower whisker": "upper whisker", "upper whisker": "lower whisker",
    "start": "end", "end": "start", "max": "min", "min": "max",
}


def _lab_marker_choices(chart, keywords):
    """Offer selectors that match the rendered chart's annotation vocabulary."""
    requested = keywords.get("kind")
    explicit_kind = requested.value if isinstance(requested, ast.Constant) and type(requested.value) is str else None
    plotly = sys.modules.get("plotly.graph_objs._figure")
    if plotly is not None and type(chart) is plotly.Figure:
        return ("max", "min", "outliers") if any(
            trace.type in {"bar", "scatter", "scattergl"} for trace in chart.data[:32]) else ()
    axes = sys.modules.get("matplotlib.axes")
    kind = explicit_kind
    if kind is None and axes is not None and type(chart) is axes.Axes and (semantics := _lab_native_semantics()):
        try:
            kind = semantics.infer(chart)
        except (AttributeError, TypeError, ValueError):
            pass
    if kind == "box":
        option = keywords.get("box_stats")
        if isinstance(option, ast.Constant):
            if option.value is False:
                return ()
            if option.value == "median":
                return ("median", "outliers")
    return _LAB_MARKER_SELECTORS.get(kind, ("max", "min") if kind is None else ())


def _lab_controls(chart, keywords, cursor, namespace, frame_type, fragment):
    for key, argument in keywords.items():
        if isinstance(argument, ast.Dict):
            group = next((name for name, value in zip(argument.keys, argument.values) if value is cursor), None)
            if group is not None:
                result = _lab_mapping_value(fragment, key, chart, group)
                if result is not None:
                    return result, False
        if key not in _LAB_GROUP_KEYS | {"palette"} or not _field_is_cursor(argument, cursor, mapping=True):
            continue
        if isinstance(argument, ast.Dict):
            provided = argument.keys
        elif isinstance(argument, (ast.List, ast.Tuple)):
            provided = argument.elts
        elif key in {"focus", "show_marker", "x_marker", "y_marker"}:
            provided = ()
        else:
            continue
        used = _selected_strings(provided, cursor)
        if key in _LAB_COLOR_KEYS | {"palette"} and isinstance(argument, (ast.List, ast.Tuple)):
            return [name for name in _LAB_PLAIN_COLORS if name not in used], False
        if key == "palette":
            continue
        groups = _lab_group_names(chart, keywords, namespace, frame_type)
        if not isinstance(argument, ast.Dict):
            if key == "show_marker":
                markers = _lab_marker_choices(chart, keywords)
                previous = None
                if provided:
                    prior_entries = provided[:provided.index(cursor)]
                    previous = next((entry.value for entry in reversed(prior_entries)
                                     if isinstance(entry, ast.Constant) and type(entry.value) is str), None)
                partner = _LAB_MARKER_PAIRS.get(previous)
                if partner in markers and partner not in used:
                    markers = (partner, *markers)
                choices = (*groups, *markers) if previous in groups and previous not in markers else (*markers, *groups)
                if argument is cursor:
                    choices = (*choices, "all", "none")
                return [name for name in choices if name not in used], False, 10
            elif key in {"x_marker", "y_marker"}:
                groups = [*groups, "max", "min"]
        return [name for name in groups if name not in used], False
    return None


def _live_lab_grid(node, namespace):
    if not isinstance(node, ast.Name):
        return None
    grid = namespace.get(node.id)
    module = sys.modules.get("farinam_lab.grid_api")
    return grid if module is not None and type(grid) is module.ChartGrid else None


def _grid_panel(grid, call):
    if call.keywords:
        coordinates = {kw.arg: kw.value for kw in call.keywords}
        args = [coordinates.get("row"), coordinates.get("col")]
    else:
        args = call.args
    if not all(isinstance(arg, ast.Constant) for arg in args):
        return None
    if len(args) == 1 and type(args[0].value) is str:
        return grid._names.get(args[0].value)
    positions = [arg.value - 1 for arg in args if type(arg.value) is int and arg.value > 0]
    if len(positions) != len(args):
        return None
    try:
        if len(positions) == 1:
            return grid._panels[positions[0]]
        if len(positions) == 2:
            return grid._cells[positions[0]][positions[1]]
    except IndexError:
        return None
    return None


def _lab_columns(node, cursor, namespace, frame_type, lab, fragment):
    kwargs = {kw.arg: kw.value for kw in node.keywords if kw.arg is not None}
    func = node.func
    name = _lab_public_call(func, namespace, lab)
    if name in _LAB_COLUMNS:
        return _lab_bound_columns(name, node, kwargs, cursor, namespace, frame_type)
    grid = _live_lab_grid(func, namespace)
    if grid is not None and len(node.args) == 1 and node.args[0] is cursor:
        return list(grid._names), False
    if not isinstance(func, ast.Attribute) or not isinstance(func.value, ast.Attribute):
        return None
    receiver = func.value
    if receiver.attr == "sns" and isinstance(receiver.value, ast.Name) and namespace.get(receiver.value.id) is lab:
        if func.attr in {"barplot", "countplot", "lineplot", "scatterplot", "boxplot", "histplot", "ecdfplot",
                         "regplot", "pointplot", "kdeplot", "violinplot", "boxenplot", "stripplot", "swarmplot",
                         "relplot", "displot", "catplot", "jointplot", "lmplot"}:
            table = kwargs.get("data", node.args[0] if node.args else None)
            for key in ("x", "y", "hue"):
                if key in kwargs and _field_is_cursor(kwargs[key], cursor):
                    return _named_columns(table, namespace, frame_type), False
            seaborn = sys.modules.get("seaborn")
            target = vars(seaborn).get(func.attr) if seaborn is not None else None
            if callable(target):
                for key in kwargs.keys() & _declared_keywords(target) & (_SEABORN_ORDER_AXES.keys() | {"order"}):
                    choices = _category_order_labels(kwargs, key, cursor, table, namespace, frame_type)
                    if choices is not None:
                        return choices
            controls = dict(kwargs, data=table)
            return _lab_controls(None, controls, cursor, namespace, frame_type, fragment)
    if func.attr != "setup" or receiver.attr != "fl":
        return None
    chart = receiver.value
    instance = namespace.get(chart.id) if isinstance(chart, ast.Name) else None
    owner = type(instance)
    bound = owner.__module__.split(".")[0] in {"matplotlib", "plotly", "seaborn", "farinam_lab"} and (
        inspect.getattr_static(owner, "fl", None) is not None
    )
    if isinstance(chart, ast.Call):
        grid = _live_lab_grid(chart.func, namespace)
        if grid is not None:
            bound = True
            instance = _grid_panel(grid, chart)
    if bound:
        for key in ("x", "y", "hue", "id_col"):
            if key in kwargs and _field_is_cursor(kwargs[key], cursor):
                return _named_columns(kwargs.get("data"), namespace, frame_type), False
        return _lab_controls(instance, kwargs, cursor, namespace, frame_type, fragment)
    return None


def _chart_columns(node, cursor, namespace, frame_type, fragment):
    express = sys.modules.get("plotly.express")
    seaborn = sys.modules.get("seaborn")
    objects = sys.modules.get("seaborn.objects")
    pyplot = sys.modules.get("matplotlib.pyplot")
    axes = sys.modules.get("matplotlib.axes")
    modules = (express, seaborn, objects, pyplot)
    lab = sys.modules.get("farinam_lab")
    if lab is not None:
        columns = _lab_columns(node, cursor, namespace, frame_type, lab, fragment)
        if columns is not None:
            return columns
    module = None
    if isinstance(node.func, ast.Name):
        function = namespace.get(node.func.id)
        if function is not None and callable(function):
            for candidate in modules:
                if candidate is None:
                    continue
                method = getattr(function, "__name__", "")
                if vars(candidate).get(method) is function:
                    module = candidate
                    break
    elif isinstance(node.func, ast.Attribute):
        receiver = node.func.value
        method = node.func.attr
        if isinstance(receiver, ast.Name):
            owner = namespace.get(receiver.id)
            if method in _PLOTLY_SPANS | _MATPLOTLIB_SPANS:
                base_module = sys.modules.get("plotly.basedatatypes")
                if method in _PLOTLY_SPANS and base_module is not None and issubclass(type(owner), base_module.BaseFigure):
                    color_keys = _PLOTLY_SPAN_COLORS
                elif method in _MATPLOTLIB_SPANS and axes is not None and issubclass(type(owner), axes.Axes):
                    color_keys = _MATPLOTLIB_SPAN_COLORS
                else:
                    return None
                if any(kw.arg in color_keys and kw.value is cursor for kw in node.keywords):
                    return _LAB_PLAIN_COLORS, False
            if owner is not None and any(owner is candidate for candidate in modules):
                module = owner
            elif (axes is not None and type(owner).__module__.startswith("matplotlib.") and
                  issubclass(type(owner), axes.Axes)):
                module = pyplot
            elif owner is not None and inspect.getattr_static(type(owner), "__getattr__", None) is not None:
                # Notebook chart styling often keeps the original module in a forwarding wrapper.
                # Static lookup never calls a property or the wrapper's attribute hooks.
                for name in ("_module", "__wrapped__"):
                    wrapped = inspect.getattr_static(owner, name, None)
                    if wrapped is not None and any(wrapped is candidate for candidate in modules):
                        module = wrapped
                        break
        elif isinstance(receiver, ast.Attribute) and isinstance(receiver.value, ast.Name):
            owner = namespace.get(receiver.value.id)
            for root, name, candidate in (("plotly", "express", express),
                                          ("seaborn", "objects", objects),
                                          ("matplotlib", "pyplot", pyplot),
                                          ("farinam_lab", "sns", seaborn),
                                          ("farinam_lab", "px", express),
                                          ("farinam_lab", "plt", pyplot)):
                if candidate is not None and owner is sys.modules.get(root) and receiver.attr == name:
                    module = candidate
                    break
    if module is None or method.startswith("_"):
        return None

    function = vars(module).get(method)
    if not callable(function):
        return None
    keywords = {kw.arg: kw.value for kw in node.keywords if kw.arg is not None}
    if module is pyplot:
        if method not in _MATPLOTLIB_COLUMNS or "data" not in keywords:
            return None
        keys, positional = _MATPLOTLIB_COLUMNS[method]
        if any(value is cursor for value in node.args[:positional]):
            return _named_columns(keywords["data"], namespace, frame_type), False
        table = keywords["data"]
    else:
        keys, data = ({
            express: (_PLOTLY_COLUMNS, "data_frame"),
            seaborn: (_SEABORN_COLUMNS, "data"),
            objects: (_OBJECT_COLUMNS, "data"),
        })[module]
        parameters = _declared_keywords(function)
        if data not in parameters:
            return None
        table = keywords.get(data, node.args[0] if node.args else None)
        if module is seaborn:
            orders = _SEABORN_ORDER_AXES.keys() | {"order"}
            for key in keywords.keys() & parameters & orders:
                labels = _category_order_labels(keywords, key, cursor, table, namespace, frame_type)
                if labels is not None:
                    return labels
        # The objects API accepts keyword mappings beyond x and y through **variables.
        if module is not objects:
            keys = keys & parameters
        if module is seaborn and method not in {"relplot", "scatterplot", "lineplot"}:
            keys = keys - {"size"}
        if module is express and method == "choropleth":
            keys = keys - {"lat", "lon"}
    for key in keywords.keys() & keys:
        if _field_is_cursor(keywords[key], cursor, mapping=key == "hover_data"):
            return _named_columns(table, namespace, frame_type), False
    return None


def _context_columns(tree, namespace, frame_type, chart_only=False, fragment='', lab_only=False):
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    cursor = next((node for node in parents if isinstance(node, ast.Constant)
                   and node.value == _MARKER), None)
    node = cursor
    while node in parents:
        node = parents[node]
        if isinstance(node, ast.Subscript) and _contains(node.slice, cursor):
            if chart_only or lab_only:
                return None
            receiver = node.value
            if isinstance(receiver, ast.Attribute) and receiver.attr in {"loc", "at", "iloc", "iat"}:
                if (receiver.attr in {"iloc", "iat"} or not isinstance(node.slice, ast.Tuple)
                    or len(node.slice.elts) < 2 or not _contains(node.slice.elts[1], cursor)):
                    return None
                receiver = receiver.value
            return _named_columns(receiver, namespace, frame_type), False
        if isinstance(node, ast.Call):
            if lab_only:
                lab = sys.modules.get("farinam_lab")
                return None if lab is None else _lab_columns(node, cursor, namespace, frame_type, lab, fragment)
            chart = _chart_columns(node, cursor, namespace, frame_type, fragment)
            if chart is not None:
                return chart
            return None if chart_only else _method_columns(node, cursor, namespace, frame_type)
    return None


def _query_fragment(fragment):
    pieces = fragment.split("`")
    if len(pieces) % 2 == 0:
        return "`" + pieces[-1], True
    # Ignore query variables and quoted string values.
    plain = "".join(pieces[::2])
    if plain.count("'") % 2 or plain.count('"') % 2:
        return None
    match = re.search(r"(?<![\w@])([^\W\d]\w*)$", fragment)
    if match:
        return match[1], False
    return ("", False) if not fragment or fragment[-1] in " ([&|~" else None


def _escape(text, quote):
    return (text.replace("\\", "\\\\").replace(quote, "\\" + quote)
            .replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t"))



def _near_prefix(name, prefix):
    """Allow one spelling error after the learner has given a specific prefix."""
    size = len(prefix)
    for end in (size - 1, size, size + 1):
        left, right = prefix, name[:end]
        if len(left) > len(right):
            left, right = right, left
        if len(right) - len(left) > 1:
            continue
        i = next((index for index, pair in enumerate(zip(left, right)) if pair[0] != pair[1]), len(left))
        if len(left) < len(right):
            if left[i:] == right[i + 1:]:
                return True
        elif i < len(left) and (left[i + 1:] == right[i + 1:] or (
            len(left[i:i + 2]) == 2 and left[i:i + 2][::-1] == right[i:i + 2]
            and left[i + 2:] == right[i + 2:]
        )):
            return True
    return False


def column_matches(source, namespace, following=""):
    pandas = sys.modules.get("pandas")
    if pandas is None or not source or len(source) > 40000:
        return None
    probe = _probe(source, following)
    bare = False
    lab_only = False
    if probe is None:
        arg = _BARE_CHART_VALUE.search(source)
        if arg and arg[1] in _CHART_COLUMN_KEYS | _LAB_COMPOUND_KEYS | _LAB_BARE_COLUMN_KEYS:
            start = arg.start(2)
            lab_only = arg[1] not in _CHART_COLUMN_KEYS
        else:
            element = _LAB_BARE_ELEMENT.search(source)
            if element is None or sys.modules.get("farinam_lab") is None:
                return None
            start = element.start(1)
            lab_only = True
        bare = True
        suffix = re.match(r"\w*", following).end()
        probe = _probe(source[:start] + '"' + source[start:], '"' + following[suffix:])
    if probe is None:
        return None
    tree, fragment, quote = probe
    resolved = _context_columns(tree, namespace, pandas.DataFrame, chart_only=bare, fragment=fragment,
                                lab_only=lab_only)
    if resolved is None or resolved[0] is None:
        return None
    columns, query, *limits = resolved
    label_prefix = fragment
    use_backticks = False
    if query:
        plain = fragment.split("`")
        if len(plain) % 2 and "".join(plain[::2]).count("'") % 2 == 0 and \
           "".join(plain[::2]).count('"') % 2 == 0:
            variable = re.search(r"(?<![\w@])@([^\W\d]\w*|)$", fragment)
            if variable:
                typed = variable[1]
                names = [name for name in namespace if not name.startswith("_")
                         and name.isidentifier() and name.startswith(typed)]
                return typed, sorted(names)[:150]
        match = _query_fragment(fragment)
        if match is None:
            return None
        fragment, use_backticks = match
        label_prefix = fragment.lstrip("`")
    elif "\\" in fragment:
        try:
            label_prefix = ast.literal_eval(quote + fragment + quote)
        except (ValueError, SyntaxError):
            return None
    prefix_key = label_prefix.casefold()
    unique = tuple(dict.fromkeys(name for name in columns if name))
    candidates = [name for name in unique if name.casefold().startswith(prefix_key)]
    if not candidates and not query and 4 <= len(prefix_key) <= 64 and len(unique) <= 4000:
        candidates = [name for name in unique if _near_prefix(name.casefold(), prefix_key)][:10]
    if limits:
        candidates = sorted(candidates, key=lambda name: name.casefold() != prefix_key)[:limits[0]]
    names = []
    for name in candidates:
        if query:
            if "`" in name:
                continue
            if use_backticks or not name.isidentifier():
                name = "`" + name + "`"
        escaped = _escape(name, quote)
        names.append(quote + escaped + quote if bare else escaped)
        if len(names) == 150:
            break
    return fragment, names


def _lab_grid_members(source, namespace):
    line = source.rsplit("\n", 1)[-1]
    match = re.search(r"(?<![\w.])(\w+)\.(\w+)$", line)
    if not match or not "grid".startswith(match[2]):
        return None
    module = sys.modules.get("farinam_lab")
    if module is None or namespace.get(match[1]) is not module:
        return None
    # Treat only a real module access as code, including inside an unfinished call.
    row = source.count("\n") + 1
    tokens = [token for token in _tokens(source) if token.start[0] == row and
              token.type not in {tokenize.ENDMARKER, tokenize.NEWLINE, tokenize.NL, tokenize.DEDENT}]
    if ([token.string for token in tokens[-3:]] != [match[1], ".", match[2]] or
            any(token.type == tokenize.ERRORTOKEN and token.string.strip() for token in tokens)):
        return None
    names = vars(module).get("__all__", ())
    if "grid" not in names:
        return None
    return match[2], ["grid", *sorted(name for name in names if name != "grid" and name.startswith(match[2]))]


def install(shell):
    if shell is None or type(shell).__name__ != "ZMQInteractiveShell":
        return False
    matchers = getattr(getattr(shell, "Completer", None), "custom_matchers", None)
    if not isinstance(matchers, list):
        return False

    try:
        from IPython.core.completer import SimpleCompletion, context_matcher
    except ImportError:
        return False

    @context_matcher(priority=110, identifier="farinam.pandas-columns")
    def matcher(context):
        lines = context.full_text.split("\n")
        prefix_lines = lines[:context.cursor_line]
        prefix = "\n".join([*prefix_lines, context.text_until_cursor])
        following = lines[context.cursor_line][len(context.text_until_cursor):]
        remainder = "\n".join([following, *lines[context.cursor_line + 1:]])
        grid_members = _lab_grid_members(prefix, shell.user_ns)
        result = grid_members or column_matches(prefix, shell.user_ns, remainder)
        if not result or not result[1]:
            return {"completions": []}
        fragment, names = result
        if fragment.startswith("`") and following.startswith("`"):
            names = [name.removesuffix("`") for name in names]
        return {
            "completions": [SimpleCompletion(name, type="function" if grid_members else "field") for name in names],
            "matched_fragment": fragment,
            "ordered": True,
            "suppress": True,
        }

    matchers[:] = [old for old in matchers if getattr(old, "matcher_identifier", None) != "farinam.pandas-columns"]
    matchers.append(matcher)
    return True
