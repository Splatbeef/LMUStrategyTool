import math
import flet as ft

class StintRow:
    """One editable stint line. Controls are updated in place, so typing never loses focus."""
    def __init__(self, view, ve: bool, laps="", driver=""):
        self.ve = ve
        self.laps = ft.TextField(
            label="Laps", value=str(laps), width=80,
            input_filter=ft.NumbersOnlyInputFilter(),
            on_change=lambda e: view.refresh_plan(),
        )
        self.start = ft.Text("", width=80)
        self.end = ft.Text("", width=80)
        self.col_a = ft.Text("", width=80)   # Total VE / Total fuel
        self.col_b = ft.Text("", width=80)   # % VE/lap / L/lap
        self.col_c = ft.Text("", width=80)   # Fuel ratio (VE only)
        self.driver = ft.TextField(label="Driver", value=driver or "", width=200)
        self.delete = ft.Button(content="Delete", on_click=lambda e, r=self: view.delete_stint_pressed(r))

        cells = [self.laps, self.start, self.end, self.col_a, self.col_b]
        if ve:
            cells.append(self.col_c)
        cells += [self.driver, self.delete]
        self.row = ft.Row(cells, expand=True)

    def set_stint(self, stint):
        if stint is None:
            for t in (self.start, self.end, self.col_a, self.col_b, self.col_c):
                t.value = ""
            return
        self.start.value = str(stint.start_lap)
        self.end.value = str(stint.end_lap)
        if self.ve:
            self.col_a.value = f"{stint.ve_used} %"
            self.col_b.value = f"{round(stint.ve_per_lap, 2)}"
            self.col_c.value = f"{math.ceil(stint.fuel_ratio * 100) / 100}"
        else:
            self.col_a.value = f"{stint.fuel_used} L"
            self.col_b.value = f"{round(stint.fuel_per_lap, 2)}"