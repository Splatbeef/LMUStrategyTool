from models import *
import pandas as pd
import datetime as dt
import math
import requests
import re
import json

from repositories.repositories import *


class ReferenceService:
    def __init__(self, repos: Repositories):
        self.URL = "https://gosetups.gg/laptimes/"
        self.track_repo = repos.track
        self.car_repo = repos.car
        self.reference_repo = repos.reference
        self.trackalias_repo = repos.trackalias
        self.caralias_repo = repos.caralias
        self.settings_repo = repos.settings

    def sync(self):
        df = self.decode(self.fetch_encoded(game="lmu"))

        missing_track_aliases=[]
        missing_car_aliases=[]
        for id, row in df.iterrows():
            car_name = row["car"]
            alias = self.caralias_repo.get_by_alias(car_name)
            if alias is None:
                if car_name not in missing_car_aliases:
                    missing_car_aliases.append(car_name)
                continue
            else:
                car = self.car_repo.get_by_name(alias.name)

            track_name = row["track"]
            alias = self.trackalias_repo.get_by_alias(track_name)
            if alias is None:
                if track_name not in missing_track_aliases:
                    missing_track_aliases.append(track_name)
                continue
            else:
                trackname = alias.name
                layout = alias.layout

            if not self.track_repo.exists(trackname, layout):
                track = Track(
                    id=None,
                    name=trackname,
                    layout=layout
                )
                self.track_repo.add(track)
            track = self.track_repo.get_by_name_layout(trackname, layout)

            laptime_s = row["seconds"]
            if laptime_s is None:
                continue
            laptime_s *= self.settings_repo.get_by_key("Laptime Multiplier").value_float
            class_id = car.carclass_id

            if self.reference_repo.exists(track.id, class_id):
                best = self.reference_repo.get_best_reference(track.id, class_id)
                if laptime_s < best.laptime:
                    newlaptime = ReferenceTime(
                        id = best.id,
                        track_id = track.id,
                        carclass_id = class_id,
                        laptime = laptime_s,
                        date_set = dt.date.today(),
                        source="GO Setups"
                    )
                    self.reference_repo.update(newlaptime)
            else:
                newlaptime = ReferenceTime(
                        id = None,
                        track_id = track.id,
                        carclass_id = class_id,
                        laptime = laptime_s,
                        date_set = dt.date.today(),
                        source="GO Setups"
                    )
                self.reference_repo.add(newlaptime)
        return {
            "tracks": sorted(missing_track_aliases),
            "cars": sorted(missing_car_aliases)
        }

    def fetch_encoded(self, game="lmu"):
        HEADERS = {"User-Agent": "Mozilla/5.0 (personal laptime scraper)"}
        html = requests.get(self.URL, params={"game": game}, headers=HEADERS, timeout=30).text

        # Each push([1,"..."]) chunk is a JS string literal; unescape and join them
        chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', html, re.S)
        stream = "".join(json.loads(f'"{c}"') for c in chunks)

        # Pull out the "encoded" object
        m = re.search(r'"encoded":', stream)
        if not m:
            raise RuntimeError("encoded payload not found – site structure changed?")
        obj, _ = json.JSONDecoder().raw_decode(stream[m.end():])
        return obj

    def to_seconds(self, t):
        m, s = t.split(":")
        return int(m) * 60 + float(s)

    def decode(self, enc):
        cars, tracks = enc["cars"], enc["tracks"]
        versions, drivers = enc["versions"], enc["drivers"]
        weather, trims = enc["weather"], enc["trims"]

        out = []
        for r in enc["rows"]:
            if len(r) < 12 or r[11] is None:      # setup exists but no lap time
                continue
            car, trk = cars[r[2]], tracks[r[3]]
            w = weather[r[13]] if len(r) > 13 and r[13] is not None else {}
            out.append({
                "id": r[0],
                "car": car[0],
                "class": car[1],
                "track": trk[0],
                "lap_time": r[11],
                "seconds": self.to_seconds(r[11]),
                "version": versions[r[10]],
                "driver": drivers[r[12]],
                "updated": r[6],
                "trims": ", ".join(trims[r[4]]),
                "air_c": w.get("airTempC"),
                "track_c": w.get("trackTempC"),
                "grip": w.get("grip"),
                "hotlap": r[15] if len(r) > 15 else None,
                "setup_url": "https://gosetups.gg" + car[3],
            })
        return pd.DataFrame(out)

    def parse_laptime(self, time) -> float:
        if pd.isna(time):
            return None
        time = str(time)
        if time == "":
            return None
        time = time.strip()
        parts = time.split(".")
        if len(parts) == 3:
            time = f"{parts[0]}:{parts[1]}.{parts[2]}"
        try:
            if ":" in time:
                parts = time.split(":")
                value = (60*int(parts[0]))+float(parts[1])
            else:
                value=float(time)
            return value
        except ValueError:
            print(f"Could not parse laptime: {time}")
            return None

    def text_from_laptime(self, laptime):
        if laptime < 60:
            return f"{laptime:.3f}"
        minutes = math.floor(laptime/60)
        seconds = laptime % 60
        return f"{minutes}:{seconds:06.3f}"   

    def save_track_alias(self, alias, name, layout):
        self.trackalias_repo.add(
            TrackAlias(
                id = None,
                alias = alias,
                name = name,
                layout = layout
            ))

    def save_car_alias(self, alias, name):
        self.caralias_repo.add(
            CarAlias(
                id = None,
                alias = alias,
                name = name,
            ))