# Install Farinam Data Studio

This guide takes you from the release ZIP to your first running notebook. The screenshots show the macOS installation with Python 3.13. If you already have VS Code set up, [install the standalone extension](#use-the-extension-in-an-existing-vs-code-setup).

## 1. Download and extract the release

Install [VS Code Desktop](https://code.visualstudio.com/download) and [Python 3.13](https://www.python.org/downloads/) first. Keep an internet connection for the initial download of extensions and libraries.

Download the [Farinam Data Studio setup ZIP](https://github.com/farinamfoghi/data-science-notebook-assist/releases/download/v1.3.51/Farinam-Data-Studio-Installer-1.3.51.zip). Extract it and open the `Farinam-Data-Studio` folder. This folder contains both installers, the `bundle` directory, and the example notebook. It installs Notebook Assist 1.3.51 in the separate Studio profile.

![The extracted release folder containing Install on Mac.command, Install on Windows.cmd, install.py, bundle, and examples](images/01-extracted-package.png)

## 2. Run the installer and locate the launcher

| System | Installation | Launcher for later |
| --- | --- | --- |
| macOS | Double-click **Install on Mac.command**. You can also run `python3 install.py` in Terminal from the extracted folder. | `Open Data Studio.command` |
| Windows | Double-click **Install on Windows.cmd**. You can also run `py -3 install.py` from that folder. | `Open Data Studio.cmd` |
| Linux | Open a terminal in the extracted folder and run `python3 install.py`. | `open-data-studio.sh` |

Wait for the installer to print **Farinam Data Studio by Farinam Foghi is installed**. It prints the launcher path and opens a Studio window. Keep the launcher for future sessions. Its window uses the Studio interpreter, extensions, and settings. If pip cannot find a compatible wheel for a newer Python version, use Python 3.13 and pass a fresh folder with `--root` when you rerun the installer.

![Recorded macOS installer output showing where to find the Studio launcher](images/02-install-complete.png)

## 3. Open and run the example notebook

In the Studio window, choose **File → Open File** and open `examples/first-notebook.ipynb` from the extracted release folder.

1. Click **Select Kernel** at the top right of the notebook.
2. Choose **Python (Farinam Data Studio)** if it appears. You can also choose **Python Environments** and select the interpreter inside your Studio installation folder. On macOS and Linux, its path ends in `python/bin/python`. On Windows, it ends in `python\Scripts\python.exe`.
3. Select the first code cell and press **Shift+Enter**. When VS Code shows Workspace Trust, review the folder and continue if you trust its contents.

![The VS Code kernel picker showing the Python 3.13 environment in the Studio installation folder](images/03-select-kernel.png)

The first code cell creates a small sales DataFrame. Run the next cell to draw the chart.

![The example notebook with executed cells, a sales table, and a revenue chart](images/04-first-notebook.png)

## 4. Try the editing tools

- **Column names.** After running the data cell, add a code cell and type `sales["re`. The completion list can offer `revenue` from the active DataFrame.
- **Parameters.** In a code cell, type a Plotly call such as `px.bar(sales, x="region", ` and pause after the comma. As you add arguments, the menu suggests the remaining parameters.
- **Table viewer.** Run the cell that displays `sales` and use **View data** in the notebook toolbar or **Open 'sales' in Data Wrangler** next to its output.

![The notebook suggestion menu showing available Plotly Express keyword arguments after a comma](images/05-parameter-suggestions.png)

## Use the extension in an existing VS Code setup

In the Command Palette, search for **Install from VSIX**. Select the command shown below and choose the downloaded file.

![The Install from VSIX command selected in the VS Code Command Palette](images/extension/install-from-vsix.png)


The [offline 1.4.0 bundle](https://github.com/farinamfoghi/data-science-notebook-assist/releases/tag/v1.4.0) includes Python and a notebook kernel on **Windows x64** and **Apple Silicon Macs**. The [standalone 1.3.51 extension](https://github.com/farinamfoghi/data-science-notebook-assist/releases/download/v1.3.51/Data-Science-Notebook-Assist-1.3.51.vsix) uses your existing Python and Jupyter environment and includes the latest completion changes.

1. Download the VSIX for your setup from GitHub Releases. In VS Code Desktop, open **Extensions → More Actions (…) → Install from VSIX…** and select the file. Review any publisher trust prompt.
2. Open a Python notebook in a workspace you trust. The offline bundle can select its included kernel for new notebooks without an existing kernel provider. With the standalone extension, select your installed Python environment as the notebook kernel.
3. Run a cell. The first run of the offline bundle prepares the included environment. You can run cells and view interactive Plotly output offline after installation.

The [notebook suggestion gallery](../README.md#see-what-the-extension-suggests) shows what the menus look like. The Studio ZIP above has its own profile, snippets, and live column completion. For more about the installation menu, see the [VS Code documentation](https://code.visualstudio.com/docs/configure/extensions/extension-marketplace#install-from-a-vsix).

## Try Matplotlib Axes suggestions

Open a Python notebook with Matplotlib in its active environment and run this cell.

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
grid_fig, axes = plt.subplots(2, 2)
```

In a new cell, try these examples separately.

- Type `ax.set_xl`, select `set_xlim`, and press **Enter** or **Tab** to insert `ax.set_xlim()`. Start typing `le` inside the call to see `left=`.
- Type `axes[0, 1].autoscale_v` and accept `autoscale_view` to insert `axes[0, 1].autoscale_view()`.
- Inside a loop over `axes.flat`, type `axis.axhli` when the loop variable is named `axis`. The menu suggests `axhline`.
- Select `lines` after typing `ax.lin` to insert the attribute `ax.lines`.

The extension reads the public methods from your installed Matplotlib, so the exact list depends on your Matplotlib version.

## Try live columns and chart categories

In the standalone extension, open a workspace you trust and run **Data Science Notebook Assist: Set Up Live Column Suggestions**. Run the command again after upgrading to refresh the helper in your local IPython profile. Restart the notebook kernel, rerun the data cell, and check that **Jupyter: Enable Kernel Completions** is enabled if suggestions are missing. Studio installs the helper automatically.

With a table named `df` containing a `Country` column, try `sns.barplot(data=df, x="Cou` in a code cell. Type inside the quotes to narrow the results. For `order=["US", "C`, the menu can suggest `CA` when it is a value in the selected column.

## Try Farinam Lab 0.8.2 completions

Run this cell in a notebook that uses Python with Pandas and Farinam Lab 0.8.2.

```python
import farinam_lab as fl
import pandas as pd

sales = pd.DataFrame({"stage": ["Visit", "Trial", "Buy"], "customers": [120, 45, 18]})
```

- In a new cell, type `fl.funnel(sales, stage="st` to see the `stage` column. Try `value="cu` for `customers`.
- Type `fl.setup(palette=` to choose a palette such as `atelier`. Type `fl.setup(preset="p` to find `paper` and `print`.
- Run `axes = fl.funnel(sales, stage="stage", value="customers")`. Type `axes.fl.` in a new cell to find chart methods such as `setup` and `to_plotly`.

![Seaborn suggests CA for order after US has been entered](images/extension/seaborn-category-order.png)

## Try the new Pandas suggestions

After following the live column setup above, run this cell in a local Jupyter notebook with Pandas installed.

```python
import pandas as pd

sales = pd.DataFrame({
    "region": ["West", "West", "East", "East"],
    "quarter": ["Q1", "Q2", "Q1", "Q2"],
    "revenue": [100, 120, 80, 90],
})
```

In a new cell, try each of these separately.

- Type `sales.pi` to see `pivot` and `pivot_table`. Select `pivot` to insert the parentheses.
- Type `sales.pivot(index="reg` to see the live column `region`. Start typing inside the `columns` and `values` quotes to find `quarter` and `revenue`.
- Type `sales.pivot_table(index="region", values="revenue", aggfunc="me` to see choices such as `mean` and `median`.
- Type `sales.groupby("region")["revenue"].pct` to see `pct_change`. Open the call and type `per` to see `periods=`.

## Follow the remaining parameters

In the standalone edition, open a Python notebook with Seaborn in its active environment and run this setup cell.

```python
import pandas as pd
import seaborn as sns

df = pd.DataFrame({"group": ["A", "A", "B", "B"], "score": [3, 5, 6, 8]})
```

In a new cell, type `sns.boxplot(data=df` and leave the cursor inside the parentheses. The faint preview shows up to 10 unused parameters as soon as you finish `data=df`. It stays visible when you type the comma.

![The ten remaining preview parameters after entering data](images/extension/boxplot-before-comma.png)

Enter `x="group",`. The preview drops `x` and brings in `color`. Keep adding arguments until you have the settings you need. Hover over the preview to see the rest or open **Trigger Suggest** from the Command Palette.

![The preview after entering x, with color added at the end](images/extension/preview-after-x.png)

For column suggestions in Studio or a local Jupyter setup with live column completion, run the data cell first. Inside `y="…"`, start typing a column from the active DataFrame, such as `sc` for `score`.

## Choose a Seaborn chart

In a Python notebook with Seaborn installed, run `import seaborn as sns`. Then type `sns.` in a new cell. Notebook Assist 1.3.50 shows a short description beside each common plotting function.

![The VS Code menu describes pairplot as Scatter per column pair and jointplot as Scatter plus side histograms](images/extension/seaborn-chart-menu.png)

| Choose | Result with the default settings |
| --- | --- |
| `countplot` | Each bar shows the number of rows in a category. |
| `barplot` | Each bar shows the mean of a numeric value for a category. |
| `histplot` | Each bar counts values within a numeric interval. |
| `pairplot` | A grid of scatter plots for pairs of numeric columns, with each column's distribution on the diagonal. |
| `jointplot` | One scatter plot with a histogram beside each axis. |

`FacetGrid`, `PairGrid`, and `JointGrid` appear under **Grid layouts**. Choose one when you want to decide what to draw in its panels. Type part of a name, such as `countp`, to narrow the menu. Press **Tab** to insert the call.

## Try Seaborn value suggestions

After running the setup cell above, type `sns.histplot(data=df, x="score", bins="")` in a new cell. Put the cursor between the quotes for `bins` and type `stu`. Select `sturges` and run the cell. The screenshot uses a sample column named `oldpeak`.

![VS Code suggests sturges for the bins argument while editing a Seaborn histogram](images/extension/seaborn-histogram-bins.png)

For a joint histogram, type `sns.jointplot(data=df, x="score", y="score", kind="hist", )`. Just before the closing parenthesis, type `binw` to see the `binwidth=` suggestion.

## Try NumPy argument suggestions

Use a Python notebook with NumPy installed in its active environment. Run this cell.

```python
import numpy as np

a = np.arange(12.0).reshape(3, 4)
```

In a new cell, type `np.mean(a, axis=0, )` and leave the cursor after the comma. The menu offers remaining arguments such as `dtype=` and `keepdims=`. Choose `keepdims=`, enter `True`, and type another comma to see the next suggestions.

![VS Code shows the remaining NumPy mean arguments after entering axis](images/extension/numpy-mean-remaining.png)

## Troubleshooting

| What you see | What to check |
| --- | --- |
| The macOS installer is blocked | In Terminal, switch to the extracted folder and run `python3 install.py`. |
| The installer cannot find Python or VS Code | Check `python3 --version` on macOS or Linux, or `py -3 --version` on Windows. Verify that VS Code Desktop is installed. You can pass its CLI path using `--code`. |
| Notebook imports are marked as missing | Select the Studio kernel again and run the data cell before typing a completion. |
| You cannot find the Studio window | Open the launcher printed after installation. You can also rerun the installer script with `--open` from the extracted folder. |
| You want to install to a different folder | Run the installer script with `--root "/path/to/your/studio"`. Use the same folder when updating or reopening from the script. |

[Back to the project README](../README.md)


## Choose a value or a live column

After typing `df.describe(include=`, select `"all"` to summarize every column type. The value choices update for the parameter you are editing.

![VS Code shows all and None for the Pandas describe include parameter](images/extension/pandas-include-all.png)

For live column completion, run the cell that creates the DataFrame in a local Jupyter environment with column completion enabled. The example uses Seaborn with a forwarding wrapper that applies chart styles. Typing `o` inside `y="…"` offers the real `oldpeak` column from the running table.

![VS Code proposes oldpeak inside the y argument of a multiline Seaborn bar plot](images/extension/seaborn-actual-column.png)

## Try Farinam Lab ranked suggestions

Use Notebook Assist 1.3.49 and install the optional [Farinam Lab 0.5.0 package](https://pypi.org/project/farinam-lab/0.5.0/) in your notebook's Python environment. In VS Code, run **Data Science Notebook Assist: Set Up Live Column Suggestions** from the Command Palette, restart the local kernel, and run this cell.

```python
import farinam_lab as fl
import matplotlib.pyplot as plt
import seaborn as sns

_, box = plt.subplots()
sns.boxplot(
    x=["East"] * 4 + ["West"] * 4,
    y=[2, 4, 5, 7, 3, 5, 6, 9],
    ax=box,
)
```

In a new cell, try these fragments separately. Pause as you type to see the suggestions.

| Type | Look for |
| --- | --- |
| `t = fl.g` | `grid` at the top. Press **Tab** to insert `t = fl.grid()`. |
| `box.fl.setup(show_marker=["lower whisker", ` | `upper whisker` first, then `median`, `q1`, `q3`, and `outliers`. |
| `box.fl.setup(show_marker=["East", ` | `West` first, followed by the available box plot markers. |
| `box.fl.setup(color={` | The plotted group names `East` and `West` as keys for the color mapping. |

The marker menu shows up to 10 matching choices. Type the first few characters of a group name to narrow the results.

## Try Farinam Lab 0.4.2 suggestions

These examples document the original 1.3.46 integration with Farinam Lab 0.4.2. That version is no longer downloadable from PyPI. For the verified 0.5.0 setup, see [the ranked suggestions above](#try-farinam-lab-ranked-suggestions).

For the original integration, use a local Jupyter kernel. In the standalone extension, run **Data Science Notebook Assist: Set Up Live Column Suggestions** from the Command Palette, restart the kernel, and run this cell.

```python
import farinam_lab as fl
import matplotlib.pyplot as plt
import pandas as pd

sales = pd.DataFrame({"region": ["West", "East"], "revenue": [2, 4]})
_, ax = plt.subplots()
ax.bar(sales["region"], sales["revenue"])
grid = fl.grid("AB / CC")
```

In a new cell, type one of these fragments and pause for the suggestion list.

| Type | Look for |
| --- | --- |
| `fl.flag_outliers(sales, col="rev` | `revenue`, read from the table in the kernel |
| `fl.style_table(sales, bar_cols=["rev` | `revenue` inside the list |
| `ax.fl.setup(bar_color={"Ea` | `East`, one of the plotted categories |
| `ax.fl.setup(bar_color=` | **Set a color by group**. Select it and use **Tab** to edit the category and color. |
| `ax.fl.setup(x_lim="ze` | `zero` for the linear Matplotlib axis |
| `grid("B` | Panel `B` from the mosaic |

Try `ax.fl.to_plotly().` to see methods on the converted Plotly figure. For a Plotly chart, the legend suggestions follow the Plotly settings accepted by Farinam Lab.
