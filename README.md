# Data Science Notebook Assist

**A focused, all-in-one notebook companion for data analysis and data science in VS Code.** See the parameters, values, and call templates that fit the code at your cursor. The suggestions use the libraries in your Python environment and run locally.

- **Find the next argument.** See the options that are still available for the call you are writing.
- **Discover chart settings and values.** Use Plotly keywords such as `title_text` and see supported values for options such as `barmode`.
- **Fill in editable templates.** Insert a contextual call template and press **Tab** to move between its fields.
- **Format and run a notebook cell.** Use **Jupyter: Format Sections, Run Cell and Select Below** from the Command Palette.

[Download the standalone 1.3.51 VSIX](https://github.com/farinamfoghi/data-science-notebook-assist/releases/download/v1.3.51/Data-Science-Notebook-Assist-1.3.51.vsix) · [Download the offline bundle](https://github.com/farinamfoghi/data-science-notebook-assist/releases/tag/v1.4.0) · [Illustrated setup guide](docs/installation.md) · [Practice notebook](examples/first-notebook.ipynb)

## What's new in 1.3.51

- **Use your table columns in Farinam Lab 0.8.2.** Get column suggestions in `waterfall`, `funnel`, `bullet`, `control`, and `hint`, including nested calls.
- **Find the settings for the chart you are editing.** See the main options in `fl.setup` and `ax.fl.setup`, choose palettes and presets, and continue with Plotly methods when a chart helper returns an interactive figure.
- **Get the next Pandas or Plotly option.** `df.plot` suggests options such as `kind`, `x`, `y`, and `stacked`. Typing `df.as` finds `astype`. Plotly suggests the four bar modes and common trace settings.

[Try the Farinam Lab 0.8.2 completions in a notebook](docs/installation.md#try-farinam-lab-082-completions).

## What's new in 1.3.50

**Pick a Seaborn chart from the suggestion menu.** Type `sns.` to see what each function draws. `pairplot` shows a scatter plot for each pair of columns by default, while `jointplot` shows a scatter plot with histograms along its sides. Grid classes have their own group in the menu so you can find the layouts for custom plots.

![The Seaborn suggestion menu in VS Code showing short descriptions for pairplot, jointplot, and other charts](docs/images/extension/seaborn-chart-menu.png)

The descriptions also explain what a bar measures. `countplot` counts rows in each group, `barplot` shows the group mean by default, and `histplot` counts values in bins by default. [Try the Seaborn menu in a notebook](docs/installation.md#choose-a-seaborn-chart).

## What's new in 1.3.49

- **Start a grid with fewer keystrokes.** Type `fl.g` and `grid` is the first suggestion. Press **Tab** to insert `fl.grid()`.
- **Find the next marker for your chart.** In a box plot, `upper whisker` moves to the top after `lower whisker`, followed by `median`, `q1`, and `q3`. In a line chart, `end` comes first after `start`. The menu skips items you have already entered.
- **Use the names in your plots.** After choosing a group, the remaining groups come first. The marker menu shows up to 10 matches at a time. Type a name to find a group beyond the initial suggestions. Grid color mappings suggest names shared by all populated panels.

These examples were tested in VS Code with the optional [Farinam Lab 0.5.0 package](https://pypi.org/project/farinam-lab/0.5.0/). [Try the ranked suggestions in a notebook](docs/installation.md#try-farinam-lab-ranked-suggestions).

## Matplotlib Axes suggestions in 1.3.44

- **Explore the full public Axes API.** Type `ax.` to see methods from your installed Matplotlib, grouped by task. The test environment exposed 276 public methods, including `set_xlim`, `clear`, and `autoscale_view`.
- **Insert parentheses with Enter or Tab.** Accept a method suggestion to get a call such as `ax.set_xlim()` with the cursor inside. Attributes such as `ax.lines` are inserted as plain names.
- **Get the same suggestions on individual subplots.** Try an indexed axis such as `axes[0, 1]` or an axis inside a loop over `axes.flat`.

[Try the Axes examples in a notebook](docs/installation.md#try-matplotlib-axes-suggestions).

## Pandas improvements in 1.3.43

- **Reshape tables with your own column names.** Find `pivot`, `pivot_table`, and `melt` as you type. In a local Jupyter kernel with live column suggestions set up, the menu can use your DataFrame's columns for arguments such as `index`, `columns`, and `values`.
- **Find `pct_change` inside grouped expressions.** Type `pct` after a DataFrame, Series, or GroupBy object. Inside the call, start typing `per` to see `periods=`.
- **See more everyday Pandas commands.** This release adds 92 entries to the suggestion catalog across Pandas functions, DataFrames, Series, and grouped objects. It adds coverage for reshaping, cleaning, rolling calculations, and summaries.
- **Choose values and chart settings.** `pivot_table` can suggest aggregation choices such as `mean` and `median`, and Pandas bar plots now suggest `color=`.

[Try the Pandas examples in a notebook](docs/installation.md#try-the-new-pandas-suggestions).

## Quick start: the standalone extension

Choose the package that fits your setup. Both install with **Extensions → More Actions (…) → Install from VSIX…** in VS Code Desktop.

| Package | Use it when |
| --- | --- |
| [Offline bundle 1.4.0](https://github.com/farinamfoghi/data-science-notebook-assist/releases/tag/v1.4.0) | You want Python, a notebook kernel, and the data science libraries together on **Windows x64** or an **Apple Silicon Mac**. Download the matching platform file. |
| [Standalone 1.3.51](https://github.com/farinamfoghi/data-science-notebook-assist/releases/download/v1.3.51/Data-Science-Notebook-Assist-1.3.51.vsix) | You already have Python 3.10+ and use VS Code's Python and Jupyter extensions. This is the latest completion update for that setup. |

1. Download your VSIX from GitHub Releases and use **Install from VSIX…**. Review any publisher trust prompt.
2. Open a Python notebook in a workspace you trust. In a new notebook, the offline bundle can select its included kernel when no kernel provider has already been selected. With the standalone extension, use your existing Python environment and notebook kernel.
3. Run a cell. On the offline bundle's first run, VS Code shows setup progress. To try the suggestions, type `sales.sort_values(by="revenue", ` after creating a `sales` DataFrame.

**Use columns from your live DataFrame.** Run **Data Science Notebook Assist: Set Up Live Column Suggestions** after installing or upgrading the standalone extension. Restart your local kernel and run the cell that creates the table. Studio sets up the helper during installation. In Seaborn, `x`, `y`, and `hue` can suggest columns, while `order` and `hue_order` suggest text categories from the selected column.

[![Seaborn suggests CA as the second category in the order list](docs/images/extension/seaborn-category-order.png)](docs/installation.md#try-live-columns-and-chart-categories)

**Chart and data coverage.** Plotly graph objects suggest settings such as `marker_line_width`. Matplotlib offers options for the selected axis scale. Seaborn's figure-level suggestions follow the selected plot kind. CSV formatting options and common standard-library calls also have better coverage.

Use **Data Science Notebook Assist: Check Python Setup** and the **Data Science Notebook Assist** Output channel if the extension can't locate your environment. [Farinam Data Studio](#set-up-the-full-python-and-jupyter-environment) is a separate installer with the Studio profile, snippets, and live column completion.

**Availability.** The Visual Studio Marketplace listing has been removed. GitHub Releases hosts the downloads.

## See what the extension suggests

**Keep the next 10 parameters in view.** The faded text shows the highest-priority options you can still set. As soon as you finish an argument, that option leaves the preview and the next one takes its place. You can see the change before typing the comma. The suggestion menu and hover text show the full list.

[![Ten Seaborn options beside the data argument in a VS Code notebook](docs/images/extension/boxplot-before-comma.png)](docs/images/extension/boxplot-before-comma.png)

[![The first ten Seaborn keyword suggestions after the opening parenthesis](docs/images/extension/seaborn-ten-arguments.png)](docs/installation.md#follow-the-remaining-parameters)

[See the next step after entering the x argument](docs/installation.md#follow-the-remaining-parameters).


**Seaborn · See valid values as you type.** Type `stu` inside `bins=""` to find `sturges`. For `jointplot(kind="hist")`, the menu offers histogram settings such as `binwidth`.

[![VS Code suggests sturges inside the bins argument of a Seaborn histogram](docs/images/extension/seaborn-histogram-bins.png)](docs/installation.md#try-seaborn-value-suggestions)

**Pandas · Find the next argument.** After you set `by="revenue"`, the list shows remaining options such as `ascending` and `na_position`. Faint hints show a few of those options at the cursor.

[![Pandas sort_values suggestions and faded hints after the by argument](docs/images/extension/pandas.png)](docs/images/extension/pandas.png)

| | |
| --- | --- |
| **Plotly layout keywords**<br>See `title_text` and `font_size` when editing `update_layout()`.<br>[![Plotly layout keywords suggestions in a VS Code notebook](docs/images/extension/plotly.png)](docs/images/extension/plotly.png) | **Plotly values**<br>See choices such as `"group"` and `"relative"` while filling in `barmode`.<br>[![Plotly values suggestions in a VS Code notebook](docs/images/extension/plotly-values.png)](docs/images/extension/plotly-values.png) |

**Editable templates · Fill in the parts you need.** Insert a contextual template, then press **Tab** to move between its fields.

[![Pandas loc template with an editable column name selected](docs/images/extension/pandas-template.png)](docs/images/extension/pandas-template.png)

**See accepted values.** After `df.describe(include=`, choose `"all"` or `None`. Seaborn's `estimator=` offers statistical choices such as `"mean"` and `"median"`. The extension uses the installed library's signature, documentation or option rules to find choices for the current parameter.

[![Pandas displays all and None as choices for include](docs/images/extension/pandas-include-all.png)](docs/images/extension/pandas-include-all.png)

### More libraries

| | |
| --- | --- |
| **NumPy**<br>After setting `axis` in `np.mean`, see the remaining arguments as you type.<br>[![NumPy suggests dtype and keepdims after the axis argument](docs/images/extension/numpy-mean-remaining.png)](docs/installation.md#try-numpy-argument-suggestions) | **Matplotlib**<br>Find `bins`, `density`, and other histogram options.<br>[![Matplotlib suggestions in a VS Code notebook](docs/images/extension/matplotlib.png)](docs/images/extension/matplotlib.png) |
| **Seaborn**<br>See grouping and visual options such as `hue`, `size`, and `style`.<br>[![Seaborn suggestions in a VS Code notebook](docs/images/extension/seaborn.png)](docs/images/extension/seaborn.png) | **SciPy**<br>See `equal_var`, `nan_policy`, and `alternative` in a two-sample t-test.<br>[![SciPy suggestions in a VS Code notebook](docs/images/extension/scipy.png)](docs/images/extension/scipy.png) |
| **scikit-learn**<br>Set `test_size`, `random_state`, or `stratify` when splitting data.<br>[![scikit-learn suggestions in a VS Code notebook](docs/images/extension/scikit-learn.png)](docs/images/extension/scikit-learn.png) | **Statsmodels**<br>Discover `missing` and `hasconst` inside an OLS call with a nested `add_constant`.<br>[![Statsmodels suggestions in a VS Code notebook](docs/images/extension/statsmodels.png)](docs/images/extension/statsmodels.png) |

## Install the extension

Download a VSIX from [GitHub Releases](https://github.com/farinamfoghi/data-science-notebook-assist/releases). In VS Code, open **Extensions → More Actions (…) → Install from VSIX…** and select the file you downloaded. See the [VS Code installation documentation](https://code.visualstudio.com/docs/configure/extensions/extension-marketplace#install-from-a-vsix).

## Set up the full Python and Jupyter environment

1. Install [VS Code Desktop](https://code.visualstudio.com/download) and [Python 3.13](https://www.python.org/downloads/). The first installation downloads Python packages and VS Code extensions.
2. Download the [Farinam Data Studio setup ZIP](https://github.com/farinamfoghi/data-science-notebook-assist/releases/download/v1.3.51/Farinam-Data-Studio-Installer-1.3.51.zip) and extract the whole archive.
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
