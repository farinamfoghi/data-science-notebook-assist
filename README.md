# Data Science Notebook Assist

**A focused, all-in-one notebook companion for data analysis and data science in VS Code.** See the parameters, values, and call templates that fit the code at your cursor. The suggestions use the libraries in your Python environment and run locally.

- **Find the next argument.** See the options that are still available for the call you are writing.
- **Discover chart settings and values.** Use Plotly keywords such as `title_text` and see supported values for options such as `barmode`.
- **Fill in editable templates.** Insert a contextual call template and press **Tab** to move between its fields.
- **Format and run a notebook cell.** Use **Jupyter: Format Sections, Run Cell and Select Below** from the Command Palette.

[Install from VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=farinamfoghi.data-science-notebook-assist) · [Download the VSIX](https://github.com/farinamfoghi/data-science-notebook-assist/releases/latest) · [Illustrated setup guide](docs/installation.md) · [Practice notebook](examples/first-notebook.ipynb)

## Quick start: the standalone extension

1. Install [Data Science Notebook Assist](https://marketplace.visualstudio.com/items?itemName=farinamfoghi.data-science-notebook-assist) and the Microsoft Python and Jupyter extensions in VS Code Desktop.
2. Open a notebook in a workspace you trust. Use **Python: Select Interpreter** to choose a Python 3.10+ environment with the libraries you use. Choose that same environment from the notebook kernel picker to run cells with its packages. Suggestions follow the notebook’s local Python environment when VS Code provides it. Jedi is included with the extension.
3. Run a cell with `import pandas as pd` and `sales = pd.DataFrame({"revenue": [2, 1]})`. In a new cell, type `sales.sort_values(by="revenue", `. Look for `ascending=` and `na_position=`.

Open **Data Science Notebook Assist: Check Python Setup** from the Command Palette if suggestions are missing. The **Data Science Notebook Assist** Output channel shows the Python path used for suggestions and any startup error. The check can also report the Python path of a running notebook kernel when Jupyter grants access. Plotly is optional for Pandas suggestions.

The standalone extension uses your Python environment and includes the static analysis engine. [Farinam Data Studio](https://github.com/farinamfoghi/data-science-notebook-assist#set-up-the-full-python-and-jupyter-environment) is a separate installer that also sets up the Python environment, notebook kernel, and Studio profile.

To try Plotly separately, run `import plotly.graph_objects as go` and `fig = go.Figure()` in a setup cell. Trigger suggestions between the quotes in `fig.update_layout(barmode="")` to see the available values. To try editable templates, type `sales.loc`, run **Python: Insert Contextual Call Template**, and use Tab to move through the fields.

## See what the extension suggests

**Pandas · Find the next argument.** After you set `by="revenue"`, the list shows remaining options such as `ascending` and `na_position`. Faint hints show a few of those options at the cursor.

[![Pandas sort_values suggestions and faded hints after the by argument](docs/images/extension/pandas.png)](docs/images/extension/pandas.png)

| | |
| --- | --- |
| **Plotly layout keywords**<br>See `title_text` and `font_size` when editing `update_layout()`.<br>[![Plotly layout keywords suggestions in a VS Code notebook](docs/images/extension/plotly.png)](docs/images/extension/plotly.png) | **Plotly values**<br>See choices such as `"group"` and `"relative"` while filling in `barmode`.<br>[![Plotly values suggestions in a VS Code notebook](docs/images/extension/plotly-values.png)](docs/images/extension/plotly-values.png) |

**Editable templates · Fill in the parts you need.** Insert a contextual template, then press **Tab** to move between its fields.

[![Pandas loc template with an editable column name selected](docs/images/extension/pandas-template.png)](docs/images/extension/pandas-template.png)

### More libraries

| | |
| --- | --- |
| **NumPy**<br>Choose an axis, data type, or mask for `np.mean`.<br>[![NumPy suggestions in a VS Code notebook](docs/images/extension/numpy.png)](docs/images/extension/numpy.png) | **Matplotlib**<br>Find `bins`, `density`, and other histogram options.<br>[![Matplotlib suggestions in a VS Code notebook](docs/images/extension/matplotlib.png)](docs/images/extension/matplotlib.png) |
| **Seaborn**<br>See grouping and visual options such as `hue`, `size`, and `style`.<br>[![Seaborn suggestions in a VS Code notebook](docs/images/extension/seaborn.png)](docs/images/extension/seaborn.png) | **SciPy**<br>See `equal_var`, `nan_policy`, and `alternative` in a two-sample t-test.<br>[![SciPy suggestions in a VS Code notebook](docs/images/extension/scipy.png)](docs/images/extension/scipy.png) |
| **scikit-learn**<br>Set `test_size`, `random_state`, or `stratify` when splitting data.<br>[![scikit-learn suggestions in a VS Code notebook](docs/images/extension/scikit-learn.png)](docs/images/extension/scikit-learn.png) | **Statsmodels**<br>Discover `missing` and `hasconst` inside an OLS call with a nested `add_constant`.<br>[![Statsmodels suggestions in a VS Code notebook](docs/images/extension/statsmodels.png)](docs/images/extension/statsmodels.png) |

## Install the extension

Open the Marketplace listing and click **Install**. To install from a file, download the VSIX from the [latest GitHub release](https://github.com/farinamfoghi/data-science-notebook-assist/releases/latest). In the VS Code Extensions panel, choose **More Actions (…) → Install from VSIX…**.

## Set up the full Python and Jupyter environment

1. Install [VS Code Desktop](https://code.visualstudio.com/download) and [Python 3.13](https://www.python.org/downloads/). The first installation downloads Python packages and VS Code extensions.
2. Download the [Farinam Data Studio setup ZIP](https://github.com/farinamfoghi/data-science-notebook-assist/releases/download/v1.0.8/Farinam-Data-Studio-v1.0.8.zip) and extract the whole archive.
3. Run **Install on Mac.command** on macOS, **Install on Windows.cmd** on Windows, or `python3 install.py` from the extracted folder on Linux.
4. In the Studio window, open `examples/first-notebook.ipynb` and select the Studio Python environment as its kernel. Run the first code cell with **Shift+Enter**.

Open Studio again using the launcher path printed by the installer. The [illustrated guide](docs/installation.md) covers the operating system commands and the first notebook run.

## What comes with the full Studio installer

- Pick a live DataFrame column in Pandas or a chart call after the data creation cell has run.
- Inspect an executed DataFrame in **View data** with column summaries, sorting, and filtering in Data Wrangler.
- Format and run a Python notebook cell with **Shift+Enter**. VS Code's **Insert Snippet** command also has templates for common operations.

The package installs a Jupyter kernel, Python and Jupyter extensions, Ruff, Data Wrangler, a dark theme, and its bundled notebook extension. Its completion engine uses local analysis. Generative AI features are disabled in the default Studio settings.

The full installer and sample notebook were tested on macOS with Python 3.13. Windows and Linux installation instructions are provided for those platforms.

## Preview or update

If you already use Studio, extract the new ZIP and run the installer again. Use the same installation folder. The installer updates the bundled extension and stock snippets. Your custom snippet edits stay in place.

## Author and license

Created by **Farinam Foghi**. See [LICENSE](LICENSE) for use and redistribution terms and the bundled pandas-stubs license for its own terms.
