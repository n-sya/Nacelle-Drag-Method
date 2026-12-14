"""Tkinter controls and Matplotlib presentation for the nacelle drag model."""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk
import warnings

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import calculations as c
import variables as v
from analysis import (
    OUTPUTS, REFERENCE_CSV, SWEEP_OUTPUTS, SWEEP_PARAMETERS, compare_textbook,
    process_rows, processed_key, read_csv, required, result_record, sweep,
    textbook_inputs, write_csv,
)


ROOT = Path(__file__).resolve().parent
IMAGES = ROOT / "images"
NAVY = "#172f46"
BLUE = "#176a82"
GREY = "#8da4b6"


def format_value(value: object) -> str:
    """Format numeric results while preserving meaningful small values."""
    if isinstance(value, float):
        if 0 < abs(value) < 0.001:
            return f"{value:.4g}"
        return f"{value:.4f}".rstrip("0").rstrip(".")
    return "N/A" if value is None else str(value)


class Panel(ttk.Frame):
    """Vertically scrollable tab with a shared, visible status field."""

    def __init__(self, parent: ttk.Notebook, title: str, description: str):
        super().__init__(parent)
        parent.add(self, text=title)
        self.status = tk.StringVar(value=description)
        ttk.Label(self, textvariable=self.status, style="Status.TLabel",
                  wraplength=750, padding=(14, 8)).pack(fill="x", side="bottom")
        canvas = tk.Canvas(self, highlightthickness=0, background="#f3f6f9")
        scroll = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        self.body = ttk.Frame(canvas, padding=14)
        window = canvas.create_window((0, 0), window=self.body, anchor="nw")
        self.body.bind("<Configure>", lambda _: canvas.configure(
            scrollregion=canvas.bbox("all")
        ))
        canvas.bind("<Configure>", lambda event: canvas.itemconfigure(
            window, width=event.width
        ))
        self.scroll_canvas = canvas

    def run(self, action) -> None:
        """Display input and file errors in the tab."""
        try:
            action()
        except (ValueError, OSError) as error:
            self.status.set(str(error))


class Table(ttk.Frame):
    """Spreadsheet-style table with scrolling and sortable headers."""

    def __init__(self, parent, height: int = 8):
        super().__init__(parent)
        self.tree = ttk.Treeview(self, show="headings", height=height)
        vertical = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.tree.tag_configure("alternate", background="#edf3f7")
        self.rows = []
        self.columns = []

    def display(self, columns: list[str], rows, *, width: int = 140) -> None:
        self.columns = list(columns)
        self.rows = list(rows)
        self.tree.configure(columns=[f"c{i}" for i in range(len(columns))])
        for index, name in enumerate(columns):
            key = f"c{index}"
            self.tree.heading(key, text=name,
                              command=lambda i=index: self.sort(i))
            self.tree.column(key, width=width, minwidth=70)
        self.render()

    def render(self) -> None:
        self.tree.delete(*self.tree.get_children())
        for index, row in enumerate(self.rows):
            self.tree.insert("", "end", values=[format_value(value) for value in row],
                             tags=("alternate",) if index % 2 else ())

    def sort(self, index: int) -> None:
        def key(row):
            value = row[index]
            try:
                return 0, float(value)
            except (ValueError, TypeError):
                return 1, str(value).casefold()

        self.rows.sort(key=key)
        self.render()


class Plot(ttk.Frame):
    """Embedded engineering figure and optional plot export."""

    def __init__(self, parent, panel: Panel, export: bool = False):
        super().__init__(parent)
        self.figure = Figure(figsize=(8, 3.1), layout="constrained", dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        if export:
            buttons = ttk.Frame(self)
            buttons.pack(fill="x")
            for extension in ("png", "svg", "pdf"):
                ttk.Button(
                    buttons, text=f"Export {extension.upper()}",
                    command=lambda ext=extension: panel.run(lambda: self.save(ext)),
                ).pack(side="left", padx=(0, 6), pady=4)

    def axes(self, count: int = 1):
        self.figure.clear()
        axes = self.figure.subplots(1, count, squeeze=False)[0]
        for axis in axes:
            axis.set_axisbelow(True)
            axis.grid(axis="y", color="#dce5eb", linewidth=0.8)
            axis.spines[["top", "right"]].set_visible(False)
        return axes

    def save(self, extension: str) -> None:
        if not self.figure.axes:
            raise ValueError("Generate a plot before exporting.")
        path = filedialog.asksaveasfilename(
            initialdir=IMAGES, defaultextension=f".{extension}",
            filetypes=[(extension.upper(), f"*.{extension}")],
        )
        if path:
            self.figure.savefig(path, format=extension, dpi=220)


class Form(ttk.LabelFrame):
    """Labelled controls with consistent entry widths and explicit units."""

    def __init__(self, parent, title: str):
        super().__init__(parent, text=title, padding=10)
        self.values = {}
        self.widgets = {}
        self.columnconfigure(1, weight=1)

    def add(self, key: str, label: str, unit: str = "", default: str = "",
            choices: tuple[str, ...] = ()) -> None:
        row = len(self.values)
        variable = tk.StringVar(value=default)
        self.values[key] = variable
        ttk.Label(self, text=label).grid(row=row, column=0, sticky="w", pady=3)
        if choices:
            widget = ttk.Combobox(self, textvariable=variable, values=choices,
                                  width=22, state="readonly")
        else:
            widget = ttk.Entry(self, textvariable=variable, width=24)
        widget.grid(row=row, column=1, sticky="ew", padx=7, pady=3)
        self.widgets[key] = widget
        ttk.Label(self, text=unit).grid(row=row, column=2, sticky="w")

    def get(self, key: str) -> str:
        return self.values[key].get().strip()

    def set(self, key: str, value: object) -> None:
        self.values[key].set(value)

    def number(self, key: str, optional: bool = False) -> float | None:
        value = self.get(key)
        if optional and not value:
            return None
        try:
            return float(value)
        except ValueError as error:
            raise ValueError(f"Enter a number for {key}.") from error


def button(parent, label: str, panel: Panel, action) -> None:
    ttk.Button(parent, text=label, command=lambda: panel.run(action)).pack(
        side="left", padx=(0, 6), pady=5
    )


def save_csv(rows, *, source: Path | None = None) -> str:
    if not rows:
        raise ValueError("Calculate results before exporting.")
    path = filedialog.asksaveasfilename(
        defaultextension=".csv", filetypes=[("CSV", "*.csv")]
    )
    if path:
        write_csv(Path(path), rows, source=source)
        return f"Exported {Path(path).name}."
    return "Export cancelled."


class EngineTab(Panel):
    """Editable single-case calculation and comparison plots."""

    def __init__(self, parent, mode: str, presets):
        title = "Existing Engine Evaluation" if mode == "A" else "Engine Sizing"
        description = (
            "Evaluate a fixed engine at its actual air and fuel flows."
            if mode == "A" else
            "Design-point resizing assumes constant bare specific thrust and TSFC. "
            "Diameter comparison assumes fixed fan-face density, axial velocity and hub ratio."
        )
        super().__init__(parent, title, description)
        self.mode = mode
        self.description = description
        self.presets = presets
        self.output = []
        self.form = Form(self.body, "Engine and flight conditions")
        self.form.grid(row=0, column=0, sticky="new", padx=(0, 12))
        self.body.columnconfigure(1, weight=1)
        fields = (
            (("air_mass_flow", "Total inlet air flow", "kg/s"),
             ("bare_net_thrust", "Bare net thrust", "kN"))
            if mode == "A" else
            (("specific_thrust", "Bare specific thrust", "m/s"),
             ("required_effective_thrust", "Required thrust per engine", "kN"))
        )
        for field in fields:
            self.form.add(*field)
        if mode == "A":
            self.form.add("fuel input", "Fuel input", default="Bare TSFC",
                          choices=("Bare TSFC", "Fuel flow"))
        self.form.add("bare_tsfc", "Bare TSFC", "g/(s·kN)")
        if mode == "A":
            self.form.add("fuel_mass_flow", "Fuel flow", "kg/s")
        self.form.add("flight input", "Flight input", default="Velocity",
                      choices=("Velocity", "Mach and temperature"))
        self.form.add("flight_velocity", "Flight velocity", "m/s")
        self.form.add("mach", "Mach number", "—")
        self.form.add("ambient_temperature", "Ambient temperature", "K")
        self.form.add("drag_constant", "Drag constant k", "—",
                      str(v.BASELINE_DRAG_CONSTANT))
        for key in ("fuel input", "flight input"):
            if key in self.form.values:
                self.form.values[key].trace_add("write", self.update_controls)
        self.update_controls()
        config = ttk.Frame(self.body)
        config.grid(row=1, column=0, columnspan=2, sticky="ew")
        ttk.Label(config, text="Cumpsty textbook verification").pack(side="left")
        self.preset = ttk.Combobox(
            config, values=[row["fan_pressure_ratio"] for row in presets],
            state="readonly", width=6,
        )
        self.preset.current(1)
        self.preset.pack(side="left", padx=7)
        button(config, "Load textbook example", self, self.load_preset)
        button(config, "Calculate", self, self.calculate)
        button(config, "Reset", self, self.reset)
        button(config, "Export results", self, self.export)
        self.reference = ttk.Label(self.body, wraplength=750)
        self.reference.grid(row=2, column=0, columnspan=2, sticky="w", pady=4)
        self.table = Table(self.body, height=15)
        self.table.grid(row=0, column=1, sticky="nsew")
        self.table.display(["Result", "Value", "Unit"], [], width=150)
        self.plot = Plot(self.body, self, export=True)
        self.plot.grid(row=3, column=0, columnspan=2, sticky="ew")
        self.reference.configure(text=description)

    def update_controls(self, *_args) -> None:
        direct = self.form.get("flight input") == "Velocity"
        for key, enabled in (("flight_velocity", direct), ("mach", not direct),
                             ("ambient_temperature", not direct)):
            self.form.widgets[key].configure(state="normal" if enabled else "disabled")
        if self.mode == "A":
            tsfc = self.form.get("fuel input") == "Bare TSFC"
            self.form.widgets["bare_tsfc"].configure(state="normal" if tsfc else "disabled")
            self.form.widgets["fuel_mass_flow"].configure(
                state="disabled" if tsfc else "normal"
            )

    def reset(self) -> None:
        for key in self.form.values:
            self.form.set(key, "")
        self.form.set("flight input", "Velocity")
        if self.mode == "A":
            self.form.set("fuel input", "Bare TSFC")
        self.form.set("drag_constant", v.BASELINE_DRAG_CONSTANT)
        self.clear_results()
        self.reference.configure(text=self.description)
        self.status.set("Enter engine data or load a textbook case.")

    def clear_results(self) -> None:
        self.output = []
        self.table.display(["Result", "Value", "Unit"], [], width=150)
        self.plot.figure.clear()
        self.plot.canvas.draw_idle()

    def load_preset(self) -> None:
        row = self.presets[self.preset.current()]
        for key, value in textbook_inputs(row, self.mode).items():
            self.form.set(key, value)
        self.form.set("flight input", "Velocity")
        if self.mode == "A":
            self.form.set("fuel input", "Bare TSFC")
        self.clear_results()
        self.reference.configure(
            text=f"Cumpsty textbook case  |  FPR {row['fan_pressure_ratio']}  "
                 f" BPR {row['bypass_ratio']}  |  Mach {row['reference_mach']} at "
                 f"{int(row['reference_altitude_ft']):,} ft  |  OPR "
                 f"{row['overall_pressure_ratio']}  |  T₀₄ "
                 f"{row['turbine_entry_temperature_k']} K"
        )
        self.status.set(self.description)

    def calculate(self) -> None:
        self.clear_results()
        number = self.form.number
        if self.form.get("flight input") == "Velocity":
            flight = {"flight_velocity": number("flight_velocity")}
        else:
            flight = {"mach": number("mach"),
                      "ambient_temperature": number("ambient_temperature")}
        k = number("drag_constant")
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", c.ApplicabilityWarning)
            if self.mode == "A":
                fuel = (
                    {"bare_tsfc": c.tsfc_to_si(number("bare_tsfc"))}
                    if self.form.get("fuel input") == "Bare TSFC"
                    else {"fuel_mass_flow": number("fuel_mass_flow")}
                )
                result = c.evaluate_existing_engine(
                    number("air_mass_flow"),
                    c.kilonewtons_to_newtons(number("bare_net_thrust")),
                    drag_constant=k, **flight, **fuel,
                )
            else:
                result = c.size_engine_for_required_thrust(
                    number("specific_thrust"), c.tsfc_to_si(number("bare_tsfc")),
                    c.kilonewtons_to_newtons(number("required_effective_thrust")),
                    drag_constant=k, **flight,
                )
        self.output = [result_record(result, self.mode)]
        record = self.output[0]
        rows = [(label, record[key], unit)
                for key, (_, label, unit, _) in OUTPUTS.items() if key in record]
        self.table.display(["Result", "Value", "Unit"], rows, width=170)
        self.draw_comparison(record)
        self.status.set(str(caught[0].message) if caught else self.description)

    def draw_comparison(self, record) -> None:
        comparisons = [
            ("Net thrust (kN)", "calc_bare_thrust_kn", "calc_effective_thrust_kn"),
            ("TSFC (g/(s·kN))", "calc_bare_tsfc_g_s_kn", "calc_effective_tsfc_g_s_kn"),
        ]
        if self.mode == "B":
            comparisons.insert(0, ("Air flow (kg/s)", "calc_bare_required_air_kg_s",
                                   "calc_corrected_required_air_kg_s"))
        else:
            comparisons.insert(1, ("Specific thrust (m/s)", "calc_bare_specific_thrust_m_s",
                                   "calc_effective_specific_thrust_m_s"))
        for axis, (label, first, second) in zip(self.plot.axes(3), comparisons):
            axis.bar(["Bare", "Corrected"], [record[first], record[second]],
                     width=0.58, color=(GREY, BLUE))
            axis.set_ylabel(label)
        self.plot.canvas.draw_idle()

    def export(self) -> None:
        self.status.set(save_csv(self.output))


class NacelleDragApp(ttk.Frame):
    """Nacelle Drag Method desktop application."""

    def __init__(self, root: tk.Tk):
        super().__init__(root)
        self.pack(fill="both", expand=True)
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), background="#f3f6f9",
                        foreground=NAVY)
        style.configure("TNotebook.Tab", padding=(10, 7))
        style.configure("TButton", padding=(8, 4))
        style.configure("Treeview", rowheight=25, background="white",
                        fieldbackground="white")
        style.configure("Status.TLabel", background="#e2ebf2")
        heading = tk.Frame(self, bg=NAVY, padx=18, pady=13)
        heading.pack(fill="x")
        tk.Label(heading, text="Nacelle Drag Method", font=("Segoe UI", 20, "bold"),
                 bg=NAVY, fg="white").pack(anchor="w")
        tk.Label(heading, text="AET Task 1.5  /  Cruise design-point calculator",
                 bg=NAVY, fg="#b9d1df").pack(anchor="w")
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)
        _, presets = read_csv(REFERENCE_CSV)
        self.panels = (
            EngineTab(self.notebook, "A", presets),
            EngineTab(self.notebook, "B", presets),
            SensitivityTab(self.notebook, presets),
            BatchTab(self.notebook),
            VerificationTab(self.notebook, presets),
            ModelTab(self.notebook),
        )
        root.bind("<MouseWheel>", self.scroll_tab, add="+")

    def scroll_tab(self, event) -> None:
        if not isinstance(event.widget, (ttk.Treeview, ttk.Combobox, tk.Text)):
            tab = self.notebook.index(self.notebook.select())
            self.panels[tab].scroll_canvas.yview_scroll(-int(event.delta / 120), "units")





def output_axis(axis, key: str, label: str | None = None) -> None:
    """Apply the output label and display units from the CSV schema."""
    _, name, unit, _ = OUTPUTS[key]
    axis.set_ylabel(f"{label or name} ({unit})" if unit != "—" else label or name)


class SensitivityTab(Panel):
    """Run one-dimensional analytical sweeps at explicitly fixed conditions."""

    def __init__(self, parent, presets):
        super().__init__(
            parent, "Sensitivity Analysis",
            "The proposed k values are illustrative sensitivity cases."
        )
        self.body.columnconfigure(1, weight=1)
        self.records = []
        self.reference_row = presets[1]
        self.form = Form(self.body, "Sweep and fixed conditions")
        self.form.grid(row=0, column=0, sticky="new", padx=(0, 10))
        self.form.add("mode", "Calculation mode", default="B", choices=("A", "B"))
        self.form.add("parameter", "Parameter", default="Drag constant k",
                      choices=tuple(label for label, _ in SWEEP_PARAMETERS.values()))
        self.form.add("minimum", "Minimum", default="0.00")
        self.form.add("maximum", "Maximum", default="0.06")
        self.form.add("points", "Number of points", "—", "4")
        self.form.add("specific thrust", "Bare specific thrust", "m/s")
        self.form.add("bare TSFC", "Bare TSFC", "g/(s·kN)")
        self.form.add("velocity", "Flight velocity", "m/s")
        self.form.add("k", "Drag constant k", "—")
        self.form.add("required thrust", "Required thrust", "kN")
        self.form.add("total air flow", "Actual total air flow", "kg/s")
        self.form.add("output", "Plot output", choices=tuple(
            OUTPUTS[key][1] for key in SWEEP_OUTPUTS
        ))
        self.form.values["mode"].trace_add("write", self.update_controls)
        self.form.values["parameter"].trace_add("write", self.update_controls)
        self.form.widgets["output"].bind("<<ComboboxSelected>>", lambda _: self.draw())
        self.load_reference()
        self.plot = Plot(self.body, self, export=True)
        self.plot.grid(row=0, column=1, sticky="nsew")
        self.note = ttk.Label(self.body, wraplength=740)
        self.note.grid(row=1, column=0, columnspan=2, sticky="w", pady=6)
        buttons = ttk.Frame(self.body)
        buttons.grid(row=2, column=0, columnspan=2, sticky="w")
        button(buttons, "Run sweep", self, self.calculate)
        button(buttons, "Load Cumpsty FPR 1.5", self, self.load_reference)
        button(buttons, "Export sweep CSV", self,
               lambda: self.status.set(save_csv(self.records)))
        self.table = Table(self.body, height=5)
        self.table.grid(row=3, column=0, columnspan=2, sticky="ew")

    def load_reference(self) -> None:
        reference = textbook_inputs(self.reference_row, "B")
        fixed = textbook_inputs(self.reference_row, "A")
        for key, value in (
            ("specific thrust", reference["specific_thrust"]),
            ("bare TSFC", reference["bare_tsfc"]),
            ("velocity", reference["flight_velocity"]),
            ("k", reference["drag_constant"]),
            ("required thrust", reference["required_effective_thrust"]),
            ("total air flow", fixed["air_mass_flow"]),
        ):
            self.form.set(key, value)
        self.update_controls()
        self.status.set("Loaded Cumpsty textbook reference conditions, FPR 1.5.")

    def parameter(self) -> str:
        return next(key for key, (label, _) in SWEEP_PARAMETERS.items()
                    if label == self.form.get("parameter"))

    def update_controls(self, *_args) -> None:
        mode_a = self.form.get("mode") == "A"
        parameter = self.parameter()
        for field, enabled in (
            ("required thrust", not mode_a), ("total air flow", mode_a),
            ("k", parameter != "k"),
            ("velocity", parameter != "flight_velocity"),
            ("specific thrust", parameter != "specific_thrust"),
        ):
            self.form.widgets[field].configure(state="normal" if enabled else "disabled")
        unit = SWEEP_PARAMETERS[parameter][1]
        for field in ("minimum", "maximum"):
            entry = self.form.widgets[field]
            row = entry.grid_info()["row"]
            self.form.grid_slaves(row=row, column=2)[0].configure(text=unit)
        labels = [OUTPUTS[key][1] for key in SWEEP_OUTPUTS
                  if not mode_a or key in SWEEP_OUTPUTS[:2] + SWEEP_OUTPUTS[3:5]]
        self.form.widgets["output"].configure(values=labels)
        if self.form.get("output") not in labels:
            self.form.set("output", labels[0])

    def calculate(self) -> None:
        form = self.form
        mode = form.get("mode")
        parameter = self.parameter()
        try:
            count = int(form.get("points"))
        except ValueError as error:
            raise ValueError("Number of points must be an integer.") from error
        self.records = sweep(
            mode, parameter, form.number("minimum"), form.number("maximum"), count,
            specific_thrust=0 if parameter == "specific_thrust" else
            form.number("specific thrust"),
            bare_tsfc=c.tsfc_to_si(form.number("bare TSFC")),
            flight_velocity=0 if parameter == "flight_velocity" else
            form.number("velocity"),
            k=0 if parameter == "k" else form.number("k"),
            fixed_thrust=c.kilonewtons_to_newtons(form.number("required thrust"))
            if mode == "B" else 0,
            air_mass_flow=form.number("total air flow") if mode == "A" else 0,
        )
        first = self.records[0]
        fixed = (
            f"Mode A  |  Actual inlet flow {first['input_fixed_air_kg_s']:.5g} kg/s"
            if mode == "A" else
            f"Mode B  |  Required thrust "
            f"{c.newtons_to_kilonewtons(first['input_required_effective_thrust_n']):.5g} kN"
        )
        other = [f"Bare TSFC {form.get('bare TSFC')} g/(s·kN)"]
        if parameter != "specific_thrust":
            other.append(f"Bare specific thrust {form.get('specific thrust')} m/s")
        if parameter != "flight_velocity":
            other.append(f"Velocity {form.get('velocity')} m/s")
        if parameter != "k":
            other.append(f"k {form.get('k')}")
        self.note.configure(text="  |  ".join([fixed, *other]))
        failures = sum(bool(row["calc_error"]) for row in self.records)
        static = any(row["calc_warning"] for row in self.records)
        message = f"{len(self.records)} points · {failures} invalid."
        if static:
            message += f" {v.STATIC_WARNING}"
        self.status.set(message)
        self.draw()

    def draw(self) -> None:
        if not self.records:
            return
        label = self.form.get("output")
        key = next(key for key in SWEEP_OUTPUTS if OUTPUTS[key][1] == label)
        parameter = self.records[0]["sweep_parameter"]
        axis, = self.plot.axes()
        values = [row["sweep_value"] for row in self.records]
        outputs = [row.get(key) for row in self.records]
        axis.plot(values, [float("nan") if val is None else val for val in outputs],
                  color=BLUE, marker="o", markersize=3, label=label)
        invalid = [row["sweep_value"] for row in self.records if row["calc_error"]]
        if invalid:
            axis.scatter(invalid, [0.07] * len(invalid), transform=axis.get_xaxis_transform(),
                         color="#b0443e", marker="x", label="Invalid point")
        if all(value is None for value in outputs):
            axis.text(0.5, 0.55, "Selected output is undefined for this sweep.",
                      transform=axis.transAxes, ha="center", color=NAVY)
        name, unit = SWEEP_PARAMETERS[parameter]
        axis.set_xlabel(name if unit == "—" else f"{name} ({unit})")
        axis.grid(True, color="#dce5eb", linewidth=0.8)
        output_axis(axis, key)
        axis.legend(loc="best")
        self.plot.canvas.draw_idle()
        self.table.display(
            [f"{name} ({unit})", label, "Issue or applicability warning"],
            [(row["sweep_value"], row.get(key),
              row["calc_error"] or row["calc_warning"]) for row in self.records],
            width=245,
        )


REFERENCE_PLOTS = {
    "Bare and effective TSFC": ("calc_bare_tsfc_g_s_kn", "calc_effective_tsfc_g_s_kn"),
    "Bare and corrected air flow": (
        "calc_bare_required_air_kg_s", "calc_corrected_required_air_kg_s"
    ),
    "Equivalent nacelle drag": ("calc_nacelle_drag_kn",),
    "Thrust penalty": ("calc_thrust_penalty_pct",),
    "TSFC increase": ("calc_tsfc_increase_pct",),
    "Effective TSFC for different k": (),
}


def plot_candidates(axis, rows, keys, columns=(), *, guides: bool = False) -> None:
    """Plot supplied candidate points against FPR or their dataset index."""
    fprs = []
    for row in rows:
        try:
            fprs.append(required(row, "fan_pressure_ratio"))
        except ValueError:
            fprs = []
            break
    x = fprs or list(range(1, len(rows) + 1))
    order = sorted(range(len(rows)), key=x.__getitem__)
    axis.set_xlabel("Fan pressure ratio" if fprs else "Candidate row")
    for key in keys:
        label = OUTPUTS[key][1]
        column = processed_key(columns, key)
        y = [rows[i].get(column) for i in order]
        axis.plot([x[i] for i in order],
                  [float("nan") if value is None else value for value in y],
                  marker="o", linestyle="-" if guides else "none", label=label)
    output_axis(axis, keys[-1])
    if len(keys) > 1:
        axis.legend()


class BatchTab(Panel):
    """Preview, process, plot, sort and export arbitrary candidate datasets."""

    def __init__(self, parent):
        super().__init__(parent, "Batch Analysis",
                         "Import a CSV or load the Cumpsty textbook reference cases.")
        self.source = None
        self.columns = []
        self.rows = []
        self.processed = []
        self.processed_mode = None
        actions = ttk.Frame(self.body)
        actions.pack(fill="x")
        button(actions, "Import CSV", self, self.import_csv)
        button(actions, "Load textbook dataset", self,
               lambda: self.load(REFERENCE_CSV, textbook=True))
        button(actions, "Process candidates", self, self.calculate)
        button(actions, "Export processed CSV", self, self.export)
        controls = ttk.Frame(self.body)
        controls.pack(fill="x", pady=5)
        self.form = Form(controls, "Batch inputs")
        self.form.pack(side="left", padx=(0, 10))
        self.form.add("mode", "Calculation mode", default="B", choices=("A", "B"))
        self.form.add("k source", "Drag constant source", default="Per row or fallback",
                      choices=("Per row or fallback", "Common k"))
        self.form.add("common k", "Common / fallback k", "—", str(v.BASELINE_DRAG_CONSTANT))
        self.form.add("common velocity", "Fallback flight velocity", "m/s")
        self.form.add("common Mach", "Fallback Mach", "—")
        self.form.add("common temperature", "Fallback temperature", "K")
        plots = Form(controls, "Candidate plot")
        plots.pack(side="left", anchor="n")
        self.plot_form = plots
        plots.add("metric", "Plot", default="Bare and effective TSFC",
                  choices=tuple(REFERENCE_PLOTS) + ("Corrected required air flow",
                                                    "Effective net thrust",
                                                    "Conditional diameter ratio"))
        plot_buttons = ttk.Frame(controls)
        plot_buttons.pack(side="left", anchor="n")
        button(plot_buttons, "Plot", self, self.draw)
        self.summary = ttk.Label(self.body, wraplength=750)
        self.summary.pack(fill="x")
        self.table = Table(self.body, height=7)
        self.table.pack(fill="x")
        self.plot = Plot(self.body, self, export=True)
        self.plot.pack(fill="x")

    def import_csv(self) -> None:
        name = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if name:
            self.load(Path(name))

    def load(self, path: Path, textbook: bool = False) -> None:
        self.columns, self.rows = read_csv(path)
        self.source = path
        self.processed = []
        self.processed_mode = None
        self.summary.configure(text="")
        self.plot.figure.clear()
        self.plot.canvas.draw_idle()
        if textbook:
            self.form.set("mode", "B")
            self.form.set("k source", "Per row or fallback")
        self.table.display(self.columns, (
            [row.get(key) for key in self.columns] for row in self.rows
        ))
        self.status.set(f"{path.name}  |  {len(self.rows)} input records.")

    def calculate(self) -> None:
        if self.source is None:
            raise ValueError("Load a candidate CSV first.")
        mode = self.form.get("mode")
        common_flight = {
            "flight_velocity": self.form.number("common velocity", optional=True),
            "mach": self.form.number("common Mach", optional=True),
            "ambient_temperature": self.form.number("common temperature", optional=True),
        }
        self.processed = process_rows(
            self.rows, mode, common_k=self.form.number("common k"),
            use_row_k=self.form.get("k source") == "Per row or fallback",
            common_flight=common_flight, columns=self.columns,
        )
        self.processed_mode = mode
        self.plot.figure.clear()
        self.plot.canvas.draw_idle()
        error_key = processed_key(self.columns, "calc_error")
        warning_key = processed_key(self.columns, "calc_warning")
        row_key = processed_key(self.columns, "calc_csv_record")
        priority = [row_key, error_key, warning_key]
        for key in ("calc_effective_tsfc_g_s_kn", "calc_nacelle_drag_kn",
                    "calc_applied_k", "calc_mode"):
            priority.append(processed_key(self.columns, key))
        columns = list(dict.fromkeys([*priority, *self.columns] +
                                     [key for row in self.processed for key in row]))
        self.table.display(columns, ([row.get(key) for key in columns]
                                     for row in self.processed))
        errors = [f"Record {row[row_key]}: {row[error_key]}" for row in self.processed
                  if row[error_key]]
        warning = any(row[warning_key] for row in self.processed)
        self.summary.configure(text="\n".join(errors[:4]) +
                               (f"\nSee table for {len(errors) - 4} more errors."
                                if len(errors) > 4 else ""))
        text = f"Mode {mode}  |  {len(self.processed) - len(errors)} valid · {len(errors)} invalid."
        self.status.set(text + (f" {v.STATIC_WARNING}" if warning else ""))

    def export(self) -> None:
        self.status.set(save_csv(self.processed, source=self.source))

    def draw(self) -> None:
        selection = self.plot_form.get("metric")
        axis, = self.plot.axes()
        if selection == "Effective TSFC for different k":
            _, rows = read_csv(REFERENCE_CSV)
            for k in v.SENSITIVITY_DRAG_CONSTANTS:
                results = process_rows(rows, "B", common_k=k, use_row_k=False)
                axis.plot([required(row, "fan_pressure_ratio") for row in results],
                          [row["calc_effective_tsfc_g_s_kn"] for row in results],
                          marker="o", label=f"k = {k:.2f}")
            axis.set_xlabel("Fan pressure ratio")
            axis.set_ylabel("Effective TSFC (g/(s·kN))")
            axis.legend()
            self.status.set(
                "Cumpsty cases only. Lines guide the eye. Alternate k values are illustrative."
            )
        else:
            if not self.processed:
                raise ValueError("Process candidate records before plotting.")
            keys = REFERENCE_PLOTS.get(selection) or {
                "Corrected required air flow": ("calc_corrected_required_air_kg_s",),
                "Effective net thrust": ("calc_effective_thrust_kn",),
                "Conditional diameter ratio": ("calc_fan_diameter_ratio",),
            }[selection]
            if not all(any(row.get(processed_key(self.columns, key)) is not None
                           for row in self.processed) for key in keys):
                raise ValueError("Selected output is unavailable for these results.")
            textbook = self.source.resolve() == REFERENCE_CSV.resolve()
            plot_candidates(axis, self.processed, keys, self.columns, guides=textbook)
            self.status.set("Cumpsty reference points. Lines guide the eye."
                            if textbook else f"Mode {self.processed_mode} candidate results.")
        self.plot.canvas.draw_idle()


class VerificationTab(Panel):
    """Compare computed textbook outputs with the rounded published answers."""

    def __init__(self, parent, presets):
        super().__init__(parent, "Verification",
                         "Verification checks the arithmetic. Physical validation requires "
                         "independent evidence of nacelle drag and losses.")
        self.presets = presets
        reference = presets[0]
        conditions = (
            f"Cumpsty and Heyes, Exercises 7.2–7.5  |  Mach {reference['reference_mach']}  "
            f" |  {int(reference['reference_altitude_ft']):,} ft  |  "
            f"{reference['flight_velocity_m_s']} m/s  |  "
            f"{c.newtons_to_kilonewtons(float(reference['required_effective_thrust_n'])):.1f} kN per engine  "
            f" |  OPR {reference['overall_pressure_ratio']}  |  "
            f"T₀₄ {reference['turbine_entry_temperature_k']} K  |  "
            f"k = {reference['drag_constant']}"
        )
        ttk.Label(self.body, text=conditions, wraplength=760).pack(anchor="w")
        actions = ttk.Frame(self.body)
        actions.pack(fill="x")
        button(actions, "Recalculate verification", self, self.calculate)
        self.inputs = Table(self.body, height=3)
        self.inputs.pack(fill="x")
        self.inputs.display(
            ["FPR", "BPR", "Bare X (m/s)", "Bare TSFC (g/(s·kN))"],
            [[row[key] for key in ("fan_pressure_ratio", "bypass_ratio",
                                  "specific_thrust_m_s", "bare_tsfc_g_s_kn")]
             for row in presets], width=160,
        )
        self.table = Table(self.body, height=9)
        self.table.pack(fill="x", pady=6)
        self.plot = Plot(self.body, self, export=True)
        self.plot.pack(fill="x")
        self.calculate()

    def calculate(self) -> None:
        rows = process_rows(self.presets, "B", common_k=v.BASELINE_DRAG_CONSTANT)
        comparisons = compare_textbook(self.presets, rows)
        self.table.display(["FPR", "Quantity", "Unit", "Published", "Calculated",
                            "Absolute difference", "Difference (%)", "Tolerance",
                            "Status"], comparisons, width=120)
        for axis, keys in zip(self.plot.axes(2), list(REFERENCE_PLOTS.values())[:2]):
            plot_candidates(axis, rows, keys, guides=True)
        self.plot.canvas.draw_idle()
        count = sum(item[-1] == "Pass" for item in comparisons)
        self.status.set(
            f"{count}/{len(comparisons)} comparisons within tolerance. "
            "Independent physical validation remains outstanding."
        )


class ModelTab(Panel):
    """Describe the method, its applicability and the open engineering decisions."""

    def __init__(self, parent):
        super().__init__(parent, "Model Information",
                         "Full methodology and references in DERIVATIONS.md and DERIVATIONS.pdf.")
        sections = [
            ("Purpose and governing equation",
             "AET Coursework Task 1.5 applies the equivalent nacelle loss force "
             "Dₙₐ꜀ = k × total inlet air flow × flight velocity. Cumpsty and Heyes, "
             "Jet Propulsion, Chapter 7 §7.6, gives the provisional empirical baseline "
             "k = 0.04. The correction represents external drag, intake losses and "
             "bypass duct losses."),
            ("Double-counting in GasTurb and aircraft thrust accounting",
             "Applying the complete k = 0.04 correction to a GasTurb cycle that already "
             "accounts for intake and bypass duct pressure losses can double-count "
             "those losses. Applying external nacelle drag again when it is already "
             "included in aircraft L/D also double-counts it. Both conventions are open."),
            ("Assumptions and scope",
             "The empirical model assumes steady cruise and comparable nacelle geometry. "
             "Mode B keeps bare specific thrust and bare TSFC constant. The conditional "
             "diameter ratio additionally holds fan-face density, axial velocity and "
             "hub-to-tip ratio fixed. Static conditions give zero lumped correction while "
             "intake and bypass duct losses may persist."),
            ("Limitations",
             "A constant cruise k has limited off-design applicability. Engine weight, "
             "detailed geometry, interference, aerodynamic design and cycle simulation "
             "are beyond this model. Textbook agreement verifies the equations. "
             "Independent physical validation remains outstanding."),
            ("Outstanding decisions",
             "Aircraft cruise Mach, altitude and thrust requirement; engine architecture, "
             "FPR, BPR, fan diameter and mass flow; applicability of k; intake recovery "
             "and duct pressure losses; evidence for an external-only or residual "
             "correction; aircraft L/D accounting; independent validation and aircraft-level "
             "engine weight and fuel-burn optimisation."),
        ]
        for index, (title, description) in enumerate(sections):
            section = ttk.LabelFrame(self.body, text=title, padding=12)
            section.pack(fill="x", pady=(0, 8))
            label = ttk.Label(section, text=description, justify="left", wraplength=730,
                              foreground="#9b3228" if index == 1 else NAVY)
            label.pack(anchor="w", fill="x")
            section.bind("<Configure>", lambda event, target=label: target.configure(
                wraplength=max(event.width - 30, 200)
            ))

