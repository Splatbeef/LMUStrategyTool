import flet as ft
from repositories.repositories import *
from models import *
from services.strategy_service import *
from services.reference_service import *
from controls.laptime_perc import *
from controls.stintrow import *

class StrategyView(ft.Container):
    def __init__(self, repos: Repositories):
        self.repos = repos
        self.strat_repo = repos.strategy
        self.car_repo = repos.car
        self.track_repo = repos.track
        self.class_repo = repos.classes
        self.fuel_repo = repos.fuel
        self.reference_repo = repos.reference
        self.times_repo = repos.laptime
        self.settings_repo=repos.settings
        self.plan_repo = repos.plans
        self.stint_repo = repos.stints
        self.stratservice = StrategyService(repos)
        self.referenceservice = ReferenceService(repos)
        
        self.content_area = ft.Container(expand=True)

        self.strategy_table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Name")),
                ft.DataColumn(ft.Text("Track")),
                ft.DataColumn(ft.Text("Car")),
                ft.DataColumn(ft.Text("Race Length")),
            ],
            rows=[]
        )

        
        super().__init__(
            expand=True,
            content=self.content_area
        )

        self.show_library()
        
    def filters(self):
        self.namefilter = ft.TextField(label="Name", on_change=self.refresh_library)

        self.trackfilter = ft.Dropdown(label="Track", on_select=self.refresh_library, editable=True, enable_filter=True)
        tracks = self.track_repo.get_all()
        for c in tracks:
            if len(c.layout)>0:
                trackstr=f"{c.name} ({c.layout})"
            else:
                trackstr=c.name
            self.trackfilter.options.append(
                ft.dropdown.Option(
                    key=str(c.id),
                    text=trackstr
                ) 
            )

        self.carfilter = ft.Dropdown(label="Car", on_select=self.refresh_library, editable=True, enable_filter=True)
        cars = self.car_repo.get_all()
        self.carfilter.options = [
            ft.dropdown.Option(
                key=str(c.id),
                text=c.name
            ) 
            for c in cars
        ]

        self.clear_filter_button = ft.Button(content="Clear Filters", on_click=self.clear_filters)

        self.filter_row = ft.Row([
            self.clear_filter_button,
            self.namefilter,
            self.carfilter,
            self.trackfilter
        ],
        expand=True)

    def clear_filters(self):
        self.trackfilter.value=None
        self.carfilter.value=None
        self.namefilter.value=None
        self.refresh_library()

    def refresh_library(self):
        if not self.namefilter.value and not self.carfilter.value and not self.trackfilter.value:
            strategies = self.strat_repo.get_all()
        elif not self.carfilter.value and not self.trackfilter.value:
            all_strategies = self.strat_repo.get_all()
            strategies = [s for s in all_strategies if self.namefilter.value.lower() in s.name.lower()]
        elif not self.namefilter.value and not self.trackfilter.value:
            strategies = self.strat_repo.get_by_car(int(self.carfilter.value))
        elif not self.namefilter.value and not self.carfilter.value:
            strategies = self.strat_repo.get_by_track(int(self.trackfilter.value))
        elif not self.namefilter.value:
            strategies = self.strat_repo.get_by_car_track(int(self.carfilter.value), int(self.trackfilter.value))
        elif not self.carfilter.value:
            all_strategies = self.strat_repo.get_by_track(int(self.trackfilter.value))
            strategies = [s for s in all_strategies if self.namefilter.value.lower() in s.name.lower()]
        elif not self.trackfilter.value:
            all_strategies = self.strat_repo.get_by_car(int(self.carfilter.value))
            strategies = [s for s in all_strategies if self.namefilter.value.lower() in s.name.lower()]
        else:
            all_strategies = self.strat_repo.get_by_car_track(int(self.carfilter.value), int(self.trackfilter.value))
            strategies = [s for s in all_strategies if self.namefilter.value.lower() in s.name.lower()]

        self.strategy_table.rows.clear()

        for strategy in strategies:
            car = self.car_repo.get_by_id(strategy.car_id)
            track = self.track_repo.get_by_id(strategy.track_id)
            if track is None:
                trackstr = ""
            elif len(track.layout) > 1:
                trackstr = f"{track.name} ({track.layout})"
            else:
                trackstr = track.name
            self.strategy_table.rows.append(
                    ft.DataRow(
                        on_select_change=lambda e, s=strategy: self.show_editor(s),
                        cells=[
                            ft.DataCell(ft.Text(strategy.name)),
                            ft.DataCell(ft.Text(trackstr)),
                            ft.DataCell(ft.Text(car.name)),
                            ft.DataCell(ft.Text(f"{strategy.race_minutes} minutes"))
                        ]
                    )
                )
        #self.update()

    def show_library(self):
        self.filters()
        self.refresh_library()
        
        self.content_area.content = ft.Column([
            ft.Row([
                ft.Text("Strategies", size=28, weight=ft.FontWeight.BOLD),
                ft.Button(content="New Strategy", on_click=lambda e: self.show_editor(None))
            ]),
            ft.Row([
                ft.Column([
                        self.filter_row,
                        self.strategy_table
                    ],
                    expand=True,
                    scroll=ft.ScrollMode.AUTO)
            ],
            expand=True)
        ])

    def show_editor(self, strategy:Strategy = None):

        self.current_strategy = strategy

        self.strategy_name = ft.TextField(
            label="Strategy Name",
            value="" if strategy is None else strategy.name
        )

        self.track_dropdown = ft.Dropdown(
            label="Track", editable=True, enable_filter=True
        )

        self.car_dropdown = ft.Dropdown(
            label="Car", editable=True, enable_filter=True
        )

        self.race_minutes = ft.TextField(
            label="Race Length (minutes)",
            value="" if strategy is None else str(strategy.race_minutes)
        )

        self.qual_minutes = ft.TextField(
            label="Qualifying Length (minutes)",
            value="" if strategy is None else str(strategy.qual_minutes)
        )

        self.tire_limit = ft.TextField(
            label="Tire Limit",
            value="" if strategy is None or strategy.tire_limit is None else str(strategy.tire_limit)
        )

        self.multiplier = ft.TextField(
            label="Fuel Usage Multiplier",
            value="1" if strategy is None else str(strategy.usage_multiplier)
        )

        self.fuel_capacity = ft.TextField(
            label="Fuel Capacity Override",
            value = "" if strategy is None or strategy.fuel_capacity_override is None else str(strategy.fuel_capacity_override)
        )

        self.ve_capacity = ft.TextField(
            label="VE Capacity Override",
            value = "" if strategy is None or strategy.ve_capacity_override is None else str(strategy.ve_capacity_override)
        )

        self.laptime_override = ft.TextField(
            label="Laptime Override (s)",
            value = "" if strategy is None or strategy.laptime_override is None else str(strategy.laptime_override)
        )

        self.laps_override = ft.TextField(
            label="Laps Override",
            value = "" if strategy is None or strategy.laps_override is None else str(strategy.laps_override)
        )

        self.calculate_button = ft.Button(content="Calculate", on_click=self.calculate_pressed)
        self.save_button = ft.Button(content="Save", on_click=self.save_pressed)
        self.delete_button = ft.Button(content="Delete", on_click=self.delete_pressed)

        self.load_tracks()
        self.load_cars()

        if self.current_strategy is not None:
            self.track_dropdown.value = str(self.current_strategy.track_id)
            self.car_dropdown.value = str(self.current_strategy.car_id)

        self.plan_presets = ft.Row(
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            wrap=False
        )
        self.plans_custom = ft.Row(
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            wrap=False
        )
        self.details = ft.Column(expand=1, spacing=20)

        self.bottomside=ft.Row([
                self.details,
                ft.VerticalDivider(),
                ft.Column([
                    ft.Text("Plan Presets",size=20,weight=ft.FontWeight.BOLD),
                    self.plan_presets,
                    ft.Divider(),
                    ft.Row([
                        ft.Text("Custom Plans",size=20,weight=ft.FontWeight.BOLD),
                        ft.Button(content="Create", on_click=self.show_plan_editor)
                    ]),
                    self.plans_custom
                    ],
                    expand=5)
                ],
                expand=True)
                


        self.content_area.content = ft.Column([
            ft.Row([
                ft.Button(
                    content="← Back",
                    on_click=lambda e: self.show_library()
                ),

                ft.Text(
                    "Strategy Editor",
                    size=28,
                    weight=ft.FontWeight.BOLD
                )
            ]),

            ft.Divider(),

            ft.Row([
                ft.Column([
                    self.strategy_name,
                    self.race_minutes,
                    self.qual_minutes
                ]),
                ft.Column([
                    self.track_dropdown,
                    self.car_dropdown,
                    self.tire_limit
                ]),
                ft.Column([
                    self.multiplier,
                    self.fuel_capacity,
                    self.ve_capacity
                ]),
                ft.Column([
                    self.laptime_override,
                    self.laps_override
                ])
            ]),

            ft.Row([
                self.calculate_button,
                self.save_button,
                self.delete_button
            ]),

            ft.Divider(),

            self.bottomside
        ])

        if strategy is not None:
            self.calculate_pressed()

    def show_plan(self, plan: RacePlan):
        strategy = self.current_strategy
        qualiplan = self.qualiplan
        car = self.car_repo.get_by_id(strategy.car_id)
        track = self.track_repo.get_by_id(strategy.track_id)
        trackstr = f"{track.name}" if len(track.layout)==0 else f"{track.name} ({track.layout})"

        self.racedetails=ft.Column([
            ft.Text("Race Details",size=24,weight=ft.FontWeight.BOLD),
            ft.Text(f"Circuit: {trackstr}", size=20),
            ft.Text(f"{plan.race_laps} Laps", size=20),
            ft.Text(f"{len(plan.stints)} Stints", size=20),
            ft.Text(f"{plan.pit_stops} Pit Stops", size=20)
        ],
        expand=1)

        laptimes=[]
        laptimes.append(ft.Text("Laptimes",size=24,weight=ft.FontWeight.BOLD))
        laptimes+=self.get_laptimes(strategy)
        self.laptimes=ft.Column(laptimes, expand=1)

        
        qualcontrols=[]
        qualcontrols.append(ft.Text("Qualifying",size=24,weight=ft.FontWeight.BOLD))
        qualcontrols.append(ft.Text(f"{qualiplan.laps} Laps", size=20))
        qualcontrols.append(ft.Text(f"Fuel Usage: {round(qualiplan.fuel_usage,2)}L per lap", size=20))
        qualcontrols.append(ft.Text(f"Fuel Needed: {qualiplan.fuel_needed}L", size=20))
        if qualiplan.fuel_ratio is not None:
            qualcontrols.append(ft.Text(f"Fuel Ratio: {math.ceil(qualiplan.fuel_ratio*100)/100} with 100% VE", size=20))
        self.qualiplan = ft.Column(qualcontrols,
                expand=1)

        self.details = ft.Row([
            self.racedetails,
            ft.VerticalDivider(),
            self.qualiplan,
            ft.VerticalDivider(),
            self.laptimes
        ],
        vertical_alignment=ft.CrossAxisAlignment.START,
        expand=2)

        self.stint_table=ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Stint", size=24)),
                ft.DataColumn(ft.Text("Laps", size=24)),
                ft.DataColumn(ft.Text("Start Lap", size=24)),
                ft.DataColumn(ft.Text("End Lap", size=24))
            ]
        )
        if car.ve:
            self.stint_table.columns.append(ft.DataColumn(ft.Text("Total VE", size=24)))
            self.stint_table.columns.append(ft.DataColumn(ft.Text("% VE/Lap", size=24)))
            self.stint_table.columns.append(ft.DataColumn(ft.Text("Fuel Ratio", size=24)))
        else:
            self.stint_table.columns.append(ft.DataColumn(ft.Text("Total Fuel", size=24)))
            self.stint_table.columns.append(ft.DataColumn(ft.Text("L/Lap", size=24)))

        self.stints = ft.Column([
            self.stint_table
        ],
        expand=3,
        scroll=ft.ScrollMode.AUTO)
        self.refresh_stints(plan.stints)
        self.content_area.content=ft.Column([
            ft.Row([
                ft.Button(
                    content="← Back",
                    on_click=lambda e: self.show_editor(strategy)
                ),

                ft.Text(
                    "Plan Viewer",
                    size=28,
                    weight=ft.FontWeight.BOLD
                )
            ]),
            ft.Divider(),
            ft.Column(self.details,
                      expand=1),
            ft.Divider(),
            self.stints
        ])

    def refresh_stints(self, stints: list[Stint]):
        self.stint_table.rows.clear()
        car = self.car_repo.get_by_id(self.current_strategy.car_id)

        for stint in stints:
            row=ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(str(stint.stint_number), size=20)),
                    ft.DataCell(ft.Text(f"{stint.laps} Laps", size=20)),
                    ft.DataCell(ft.Text(f"Lap {stint.start_lap}", size=20)),
                    ft.DataCell(ft.Text(f"Lap {stint.end_lap}", size=20)),
                ]
            )
            if car.ve:
                row.cells.append(ft.DataCell(ft.Text(f"{stint.ve_used} %", size=20)))
                row.cells.append(ft.DataCell(ft.Text(f"{round(stint.ve_per_lap, 2)}", size=20)))
                row.cells.append(ft.DataCell(ft.Text(f"{math.ceil(stint.fuel_ratio*100)/100}", size=20)))
            else:
                row.cells.append(ft.DataCell(ft.Text(f"{stint.fuel_used} L", size=20)))
                row.cells.append(ft.DataCell(ft.Text(f"{round(stint.fuel_per_lap,2)}", size=20)))

            self.stint_table.rows.append(row)

    def create_plan_card(self, plan: RacePlan, custom: bool = False) -> ft.Card:
        on_click = (lambda e: self.show_plan_editor(plan=plan)) if custom \
                   else (lambda e: self.show_plan(plan))
        return ft.Card(
            content=ft.Container(
                padding=15, width=250, on_click=on_click,
                content=ft.Column([
                    ft.Text(plan.name, size=20, weight=ft.FontWeight.BOLD),
                    ft.Divider(),
                    ft.Text(f"{len(plan.stints)} Stints"),
                    ft.Text(f"{plan.pit_stops} Pit Stops"),
                ])
            )
        )

    def get_laptimes(self, strategy: Strategy) -> list:
        laptimes=[]
        track = self.track_repo.get_by_id(strategy.track_id)
        car = self.car_repo.get_by_id(strategy.car_id)
        reference = self.reference_repo.get_best_reference(strategy.track_id, car.carclass_id)
        if reference is not None:
            reference_str = self.referenceservice.text_from_laptime(reference.laptime)
            laptimes.append(ft.Text(f"Reference Time: {reference_str}"))

        setting = self.settings_repo.get_by_key("Laptime Sessiontypes")
        if setting.value_int==1:
            practicetime = self.times_repo.get_by_track_car_session(track.id, car.id, "Practice")
            if practicetime is not None:
                practicetimestr = self.referenceservice.text_from_laptime(practicetime.laptime)
                if reference is not None:
                    laptimes.append(
                        ft.Row([
                            ft.Text(f"Practice PB: {practicetimestr}"),
                            LapTimePerc(practicetime.laptime, reference.laptime)
                        ])
                    )
                else:
                    laptimes.append(
                        ft.Row([
                            ft.Text(f"Practice PB: {practicetimestr}")
                        ])
                    )
        elif setting.value_int == 2:
            qualitime = self.times_repo.get_by_track_car_session(track.id, car.id, "Qualifying Practice")
            if qualitime is not None:
                qualitimestr = self.referenceservice.text_from_laptime(qualitime.laptime)
                if reference is not None:
                    laptimes.append(
                        ft.Row([
                            ft.Text(f"Qualifying Practice PB: {qualitimestr}"),
                            LapTimePerc(qualitime.laptime, reference.laptime)
                        ])
                    )
                else:
                    laptimes.append(
                        ft.Row([
                            ft.Text(f"Qualifying Practice PB: {qualitimestr}")
                        ])
                    )
            racetime = self.times_repo.get_by_track_car_session(track.id, car.id, "Race Practice")
            if racetime is not None:
                racetimestr = self.referenceservice.text_from_laptime(racetime.laptime)
                if reference is not None:
                    laptimes.append(
                        ft.Row([
                            ft.Text(f"Race Practice PB: {racetimestr}"),
                            LapTimePerc(racetime.laptime, reference.laptime)
                        ])
                    )
                else:
                    laptimes.append(
                        ft.Row([
                            ft.Text(f"Race Practice PB: {racetimestr}")
                        ])
                    )

        qualitime = self.times_repo.get_by_track_car_session(track.id, car.id, "Qualifying")
        if qualitime is not None:
            qualitimestr = self.referenceservice.text_from_laptime(qualitime.laptime)
            if reference is not None:
                laptimes.append(
                    ft.Row([
                        ft.Text(f"Qualifying PB: {qualitimestr}"),
                        LapTimePerc(qualitime.laptime, reference.laptime)
                    ])
                )
            else:
                laptimes.append(
                    ft.Row([
                        ft.Text(f"Qualifying PB: {qualitimestr}")
                    ])
                )
        racetime = self.times_repo.get_by_track_car_session(track.id, car.id, "Race")
        if racetime is not None:
            racetimestr = self.referenceservice.text_from_laptime(racetime.laptime)
            if reference is not None:
                laptimes.append(
                    ft.Row([
                        ft.Text(f"Race PB: {racetimestr}"),
                        LapTimePerc(racetime.laptime, reference.laptime)
                    ])
                )
            else:
                laptimes.append(
                    ft.Row([
                        ft.Text(f"Race PB: {racetimestr}")
                    ])
                )
        return laptimes

    def load_cars(self):
        self.car_dropdown.options = []

        cars = sorted(
            self.car_repo.get_all(),
            key=lambda c: (
                self.class_repo.get_by_id(c.carclass_id).name,
                c.name.lower()
            )
        )
        
        for c in cars:
            self.car_dropdown.options.append(
            ft.dropdown.Option(
                key=str(c.id),
                text=f"{c.name}"
            ) )

    def load_tracks(self):
        tracks = sorted(
            self.track_repo.get_all(),
            key=lambda t: (t.name.lower(), t.layout.lower())
        )
        for c in tracks:
            if len(c.layout)>0:
                trackstr=f"{c.name} ({c.layout})"
            else:
                trackstr=c.name
            self.track_dropdown.options.append(
                ft.dropdown.Option(
                    key=str(c.id),
                    text=trackstr
                ) 
            )

    def checks(self):
        if self.strategy_name.value == "":
            dialog = ft.AlertDialog(
                modal=False,
                alignment=ft.Alignment.CENTER,
                title=ft.Text(f"No Name Found"),
                title_padding = ft.Padding.all(25),
                content=ft.Text("Enter a strategy name")
            )
            self.page.show_dialog(dialog)
            self.page.update()
            return False
        try:
            trackid = int(self.track_dropdown.value)
        except:
            dialog = ft.AlertDialog(
                modal=False,
                alignment=ft.Alignment.CENTER,
                title=ft.Text(f"No Track Found"),
                title_padding = ft.Padding.all(25),
                content=ft.Text("No track selected")
            )
            self.page.show_dialog(dialog)
            self.page.update()
            return False
        
        try:
            carid = int(self.car_dropdown.value)
        except:
            dialog = ft.AlertDialog(
                modal=False,
                alignment=ft.Alignment.CENTER,
                title=ft.Text(f"No Car Found"),
                title_padding = ft.Padding.all(25),
                content=ft.Text("No car selected")
            )
            self.page.show_dialog(dialog)
            self.page.update()
            return False
        
        if not self.fuel_repo.exists(trackid, carid):
            track = self.track_repo.get_by_id(trackid)
            trackstr = f"{track.name}" if track.layout is None else f"{track.name} ({track.layout})"
            car = self.car_repo.get_by_id(carid)
            dialog = ft.AlertDialog(
                modal=False,
                alignment=ft.Alignment.CENTER,
                title=ft.Text(f"No Fuel Usage Found"),
                title_padding = ft.Padding.all(25),
                content=ft.Column([
                    ft.Text(f"No fuel usage found for {car.name} on {trackstr}"),
                    ft.Text("Please add the fuel usage first, before calculating the strategy")
                ],
                expand=False)
            )
            self.page.show_dialog(dialog)
            self.page.update()
            return False

        if self.laps_override.value:
            try:
                int(self.laps_override.value)
            except:
                dialog = ft.AlertDialog(
                    modal=False,
                    alignment=ft.Alignment.CENTER,
                    title=ft.Text(f"Laps Override Invalid"),
                    title_padding = ft.Padding.all(25),
                    content=ft.Text("The laps override must be integer")
                )
                self.page.show_dialog(dialog)
                self.page.update()
                return False
        if self.laptime_override.value:
            try:
                self.parse_laptime(self.laptime_override.value)
            except:
                dialog = ft.AlertDialog(
                    modal=False,
                    alignment=ft.Alignment.CENTER,
                    title=ft.Text(f"Laptime Override Invalid"),
                    title_padding = ft.Padding.all(25),
                    content=ft.Text("The laptime override must be in a valid laptime format (00:00.000)")
                )
                self.page.show_dialog(dialog)
                self.page.update()
                return False


        car = self.car_repo.get_by_id(carid)
        if not self.reference_repo.exists(trackid, car.carclass_id):
            if not self.laptime_override.value:
                dialog = ft.AlertDialog(
                    modal=False,
                    alignment=ft.Alignment.CENTER,
                    title=ft.Text(f"No Reference"),
                    title_padding = ft.Padding.all(25),
                    content=ft.Text("No reference for that track/class combination. Please use a laptime override instead.")
                )
                self.page.show_dialog(dialog)
                self.page.update()
                return False

        try:
            self.parse_racetime(self.race_minutes.value)
        except:
            dialog = ft.AlertDialog(
                modal=False,
                alignment=ft.Alignment.CENTER,
                title=ft.Text(f"No Race Length Found"),
                title_padding = ft.Padding.all(25),
                content=ft.Text("No race length selected")
            )
            self.page.show_dialog(dialog)
            self.page.update()
            return False
        try:
            self.parse_racetime(self.qual_minutes.value)
        except:
            dialog = ft.AlertDialog(
                modal=False,
                alignment=ft.Alignment.CENTER,
                title=ft.Text(f"No Qualifying Length Found"),
                title_padding = ft.Padding.all(25),
                content=ft.Text("No qualifying length selected")
            )
            self.page.show_dialog(dialog)
            self.page.update()
            return False
        try:
            int(self.multiplier.value)
        except:
            dialog = ft.AlertDialog(
                modal=False,
                alignment=ft.Alignment.CENTER,
                title=ft.Text(f"No Valid Multipliet Found"),
                title_padding = ft.Padding.all(25),
                content=ft.Text("No valid fuel multiplier selected. This value must be integer.")
            )
            self.page.show_dialog(dialog)
            self.page.update()
            return False
        
        return True

    def get_custom_plans(self, strategy: Strategy) -> list[RacePlan]:
        custom_plans = self.plan_repo.get_by_strategy(strategy.id)
        for plan in custom_plans:
            stints = self.stint_repo.get_by_plan(plan.id)
            plan.stints = stints
        return custom_plans

    def calculate_pressed(self, e=None):
        
        if not self.checks():
            return
        trackid = int(self.track_dropdown.value)
        carid = int(self.car_dropdown.value)

        if self.current_strategy is not None:
            id=self.current_strategy.id
        else:
            id=None
        try:
            strategy=Strategy(
                id=id,
                name = self.strategy_name.value,
                track_id = trackid,
                car_id = carid,
                race_minutes = self.parse_racetime(self.race_minutes.value),
                qual_minutes = self.parse_racetime(self.qual_minutes.value),
                laptime_override = self.parse_laptime(self.laptime_override.value),
                laps_override = self.parse_int(self.laps_override.value),
                usage_multiplier = int(self.multiplier.value),
                fuel_capacity_override = self.parse_int(self.fuel_capacity.value),
                ve_capacity_override = self.parse_int(self.ve_capacity.value),
                tire_limit = self.parse_int(self.tire_limit.value)
            )
        except Exception as ex:
            print(f"Strategy making failed: {ex}")
            return
        self.current_strategy=strategy
        result = self.stratservice.calculate(self.current_strategy)
        self.qualiplan = result.quali_plan
        self.plan_presets.controls=[]
        for plan in result.raceplan_presets:
            self.plan_presets.controls.append(self.create_plan_card(plan))

        custom_plans = self.get_custom_plans(self.current_strategy)
        self.plans_custom.controls = [self.create_plan_card(p, custom=True) for p in custom_plans]

        details=[]
        details.append(ft.Text("Laptimes",size=20,weight=ft.FontWeight.BOLD))
        details+=self.get_laptimes(self.current_strategy)
        #Reference Lap
        #PBs
        details.append(ft.Divider())
        details.append(ft.Text("Qualifying",size=20,weight=ft.FontWeight.BOLD))
        details.append(ft.Text(f"{result.quali_plan.laps} Laps"))
        details.append(ft.Text(f"Fuel Usage: {round(result.quali_plan.fuel_usage,2)}L per lap"))
        details.append(ft.Text(f"Fuel Needed: {result.quali_plan.fuel_needed}L"))
        if result.quali_plan.fuel_ratio is not None:
            details.append(ft.Text(f"Fuel Ratio: {math.ceil(result.quali_plan.fuel_ratio*100)/100} with 100% VE"))
        details.append(ft.Divider())
        details.append(ft.Text("Race",size=20,weight=ft.FontWeight.BOLD))
        details.append(ft.Text(f"{result.race_laps} Laps"))
        self.details.controls=details
        
        self.update()

    def save_pressed(self, e):
        if not self.checks():
            return
        trackid = int(self.track_dropdown.value)
        carid = int(self.car_dropdown.value)

        if self.current_strategy is not None:
            id=self.current_strategy.id
        else:
            id=None
        try:
            strategy=Strategy(
                id=id,
                name = self.strategy_name.value,
                track_id = trackid,
                car_id = carid,
                race_minutes = self.parse_racetime(self.race_minutes.value),
                qual_minutes = self.parse_racetime(self.qual_minutes.value),
                laptime_override = self.parse_laptime(self.laptime_override.value),
                laps_override = self.parse_int(self.laps_override.value),
                usage_multiplier = int(self.multiplier.value),
                fuel_capacity_override = self.parse_int(self.fuel_capacity.value),
                ve_capacity_override = self.parse_int(self.ve_capacity.value),
                tire_limit = self.parse_int(self.tire_limit.value)
            )
        except Exception as ex:
            print(f"Strategy making failed: {ex}")
            return
        if id is not None:
            self.strat_repo.update(strategy)
        else:
            strategy.id = self.strat_repo.add(strategy)

        self.current_strategy=strategy
        dialog = ft.AlertDialog(
            modal=False,
            alignment=ft.Alignment.CENTER,
            title=ft.Text(f"Saving Succesful"),
            title_padding = ft.Padding.all(25),
            content=ft.Text(f"Strategy was saved as {self.strategy_name.value}")
        )
        self.page.show_dialog(dialog)
        self.page.update()
        return

    def delete_pressed(self, e):
        if self.current_strategy is not None:
            id=self.current_strategy.id
        else:
            return
        self.strat_repo.delete(id)
        dialog = ft.AlertDialog(
            modal=False,
            alignment=ft.Alignment.CENTER,
            title=ft.Text(f"Strategy Deleted"),
            title_padding = ft.Padding.all(25),
            content=ft.Text(f"Strategy was succesfully deleted")
        )
        self.show_library()
        self.page.update()
        self.page.show_dialog(dialog)

    # service layer hooks
    def _push_stint_laps(self) -> int | None:
        """Max laps in one stint on a full tank (the 'push' stint)."""
        return self.stratservice.get_limiting_stint_laps(self.current_strategy)

    def _build_stints(self, lap_counts: list[int]) -> list[Stint]:
        """Return one fully calculated Stint per lap count (start/end lap, fuel or VE...)."""
        return self.stratservice.build_stints(self.current_strategy, lap_counts)

    def _persist_plan(self, plan: RacePlan):
        if plan.id is not None:
            self.plan_repo.update(plan)
            for stint in self.stint_repo.get_by_plan(plan.id):
                self.stint_repo.delete(stint.id)
            #delete all stints
        else:
            plan.id = self.plan_repo.add(plan) 
        #add all stints
        for stint in plan.stints:
            stint.plan_id = plan.id
            self.stint_repo.add(stint)
            
    @staticmethod
    def _to_laps(text) -> int:
        try:
            return max(int(text), 0)
        except (TypeError, ValueError):
            return 0

    def _dialog(self, title: str, message: str):
        self.page.show_dialog(ft.AlertDialog(
            modal=False, alignment=ft.Alignment.CENTER,
            title=ft.Text(title), title_padding=ft.Padding.all(25),
            content=ft.Text(message)
        ))
        self.page.update()

    def show_plan_editor(self, e=None, plan: RacePlan = None):
        strategy = self.current_strategy
        car = self.car_repo.get_by_id(strategy.car_id)
        track = self.track_repo.get_by_id(strategy.track_id)
        trackstr = track.name if len(track.layout) == 0 else f"{track.name} ({track.layout})"

        self.editing_plan = plan
        self.race_laps = self.stratservice.get_race_laps(strategy)
        self.push_laps = self._push_stint_laps()

        self.plan_name = ft.TextField(label="Plan Name", value="" if plan is None else plan.name)
        self.remaining_text = ft.Text("", size=20, weight=ft.FontWeight.BOLD)
        self.stint_count_text = ft.Text("", size=20)
        self.pit_count_text = ft.Text("", size=20)

        save_button = ft.Button(content="Save", on_click=self.plan_save_pressed)
        delete_button = ft.Button(content="Delete", on_click=self.plan_delete_pressed,
                                  disabled=plan is None)

        self.racedetails = ft.Column([
            ft.Text("Race Details", size=24, weight=ft.FontWeight.BOLD),
            ft.Text(f"Circuit: {trackstr}", size=20),
            ft.Text(f"{self.race_laps} Laps", size=20),
            ft.Text(f"Push stint: {self.push_laps:.2f} laps" if self.push_laps else "Push stint: n/a", size=20),
            ft.Divider(),
            self.remaining_text,
            self.stint_count_text,
            self.pit_count_text,
            ft.Divider(),
            self.plan_name,
            ft.Row([save_button, delete_button]),
        ], expand=1)

        header = ft.Row([
            ft.Text("Laps", width=80), ft.Text("Start Lap", width=80), ft.Text("End Lap", width=80),
        ], expand=True)
        if car.ve:
            header.controls += [ft.Text("Total VE", width=80), ft.Text("% VE/Lap", width=80),
                                ft.Text("Fuel Ratio", width=80)]
        else:
            header.controls += [ft.Text("Total Fuel", width=80), ft.Text("L/Lap", width=80)]
        header.controls.append(ft.Text("Driver", width=200))

        self.stint_rows: list[StintRow] = []
        self.stint_table = ft.Column([], expand=True, scroll=ft.ScrollMode.AUTO)

        if plan is not None and plan.stints:
            for s in plan.stints:
                self._add_row(car.ve, laps=s.laps, driver=s.driver)
        else:
            self._add_row(car.ve)

        self.stint_col = ft.Column([
            header,
            self.stint_table,
            ft.Button(content="Add Stint", on_click=self.add_stint_pressed),
        ], expand=5)

        self.refresh_plan(update=False)

        self.content_area.content = ft.Column([
            ft.Row([
                ft.Button(content="← Back", on_click=lambda e: self.show_editor(strategy)),
                ft.Text("Plan Editor", size=28, weight=ft.FontWeight.BOLD),
            ]),
            ft.Divider(),
            ft.Row([self.racedetails, ft.VerticalDivider(), self.stint_col],
                   expand=True, vertical_alignment=ft.CrossAxisAlignment.START),
        ])

    def _add_row(self, ve: bool, laps="", driver=""):
        row = StintRow(self, ve, laps=laps, driver=driver)
        self.stint_rows.append(row)
        self.stint_table.controls.append(row.row)

    def refresh_plan(self, update: bool = True):
        """Recalculate every stint from the lap counts and update the table in place."""
        lap_counts = [self._to_laps(r.laps.value) for r in self.stint_rows]
        planned = sum(lap_counts)
        stints = self._build_stints([n for n in lap_counts if n]) if planned else []

        it = iter(stints)
        for row, n in zip(self.stint_rows, lap_counts):
            over_push = bool(self.push_laps) and n > self.push_laps
            row.laps.border_color = ft.Colors.RED if over_push else None
            row.set_stint(next(it) if n else None)

        remaining = self.race_laps - planned
        if remaining > 0:
            self.remaining_text.value, self.remaining_text.color = f"{remaining} laps still to plan", None
        elif remaining == 0:
            self.remaining_text.value, self.remaining_text.color = "Race fully planned", ft.Colors.GREEN
        else:
            self.remaining_text.value, self.remaining_text.color = f"Over by {-remaining} laps", ft.Colors.RED

        n_stints = len([n for n in lap_counts if n])
        self.stint_count_text.value = f"{n_stints} Stints"
        self.pit_count_text.value = f"{max(n_stints - 1, 0)} Pit Stops"

        if update:
            self.update()

    def add_stint_pressed(self, e):
        car = self.car_repo.get_by_id(self.current_strategy.car_id)
        self._add_row(car.ve)
        self.refresh_plan()

    def delete_stint_pressed(self, row: StintRow):
        if len(self.stint_rows) <= 1:
            self._dialog("Can't Delete", "A plan needs at least one stint.")
            return
        self.stint_rows.remove(row)
        self.stint_table.controls.remove(row.row)
        self.refresh_plan()

    def plan_save_pressed(self, e=None):
        strategy = self.current_strategy
        if strategy is None or strategy.id is None:
            self._dialog("Save Strategy First", "Save the strategy before saving a custom plan.")
            return
        name = self.plan_name.value.strip()
        if not name:
            self._dialog("No Name Found", "Enter a plan name.")
            return

        lap_counts = [self._to_laps(r.laps.value) for r in self.stint_rows]
        if any(n == 0 for n in lap_counts):
            self._dialog("Empty Stint", "Every stint needs a lap count (or delete the empty row).")
            return
        remaining = self.race_laps - sum(lap_counts)
        if remaining != 0:
            self._dialog("Race Not Fully Planned",
                         f"{abs(remaining)} laps {'still to plan' if remaining > 0 else 'too many'}.")
            return

        stints = self._build_stints(lap_counts)
        for i, (stint, row) in enumerate(zip(stints, self.stint_rows), start=1):
            stint.stint_number = i
            stint.driver = row.driver.value.strip() or None

        plan = self.editing_plan
        push_laps = math.floor(self._push_stint_laps())
        make_home_lap = self.race_laps - push_laps
        if plan is None:
            # adjust to your RacePlan constructor
            
            plan = RacePlan(id=None, name=name, strategy_id=strategy.id, race_laps=self.race_laps,
                            pit_stops=len(stints) - 1, make_home_lap=make_home_lap, stints=stints)
        else:
            plan.name, plan.stints, plan.pit_stops, plan.make_home_lap = name, stints, len(stints) - 1, make_home_lap

        self._persist_plan(plan)
        self.editing_plan = plan
        self.racedetails.controls[-1].controls[1].disabled = False   # enable Delete
        self._dialog("Saving Successful", f"Plan was saved as {name}")

    def plan_delete_pressed(self, e=None):
        if self.editing_plan is None or self.editing_plan.id is None:
            return
        self.plan_repo.delete(self.editing_plan.id)   # assumes stints cascade
        self.show_editor(self.current_strategy)

    def parse_laptime(self, time: str) -> float | None:
        if time is None or time.strip() == "":
            return None
        time=time.strip()
        if ":" in time:
            minutes = int(time.split(":")[0])
            seconds = float(time.split(":")[1])
            time=60*minutes+seconds
        return float(time)

    def parse_racetime(self, time: str) -> int:
        if ":" in time:
            hours=int(time.split(":")[0])
            minutes=int(time.split(":")[1])
            time = 60*hours+minutes
        return int(time)

    def parse_int(self, value: str) -> int | None:
        if value is None or value.strip() == "":
            return None
        return int(value)