import tkinter as tk
from tkinter import ttk

from cities import CITIES
from weather import WeatherError, compare_temperatures, get_weather_data


class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("都市の天気検索・比較アプリ")
        self.root.minsize(520, 360)

        main_frame = ttk.Frame(root, padding=16)
        main_frame.grid(row=0, column=0, sticky="nsew")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)

        city_names = tuple(CITIES)
        self.weather_city = tk.StringVar()
        self.weather_result = tk.StringVar()
        self.first_city = tk.StringVar()
        self.second_city = tk.StringVar()
        self.comparison_result = tk.StringVar()

        weather_frame = ttk.LabelFrame(main_frame, text="1都市の天気", padding=12)
        weather_frame.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        weather_frame.columnconfigure(1, weight=1)

        ttk.Label(weather_frame, text="都市：").grid(
            row=0, column=0, sticky="w", padx=(0, 8), pady=4
        )
        ttk.Combobox(
            weather_frame,
            textvariable=self.weather_city,
            values=city_names,
            state="readonly",
        ).grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Button(
            weather_frame, text="天気を表示", command=self.show_weather
        ).grid(row=0, column=2, padx=(8, 0), pady=4)
        ttk.Label(
            weather_frame,
            textvariable=self.weather_result,
            justify="left",
            wraplength=460,
        ).grid(row=1, column=0, columnspan=3, sticky="w", pady=(8, 0))

        comparison_frame = ttk.LabelFrame(main_frame, text="2都市の比較", padding=12)
        comparison_frame.grid(row=1, column=0, sticky="ew")
        comparison_frame.columnconfigure(1, weight=1)

        ttk.Label(comparison_frame, text="1つ目：").grid(
            row=0, column=0, sticky="w", padx=(0, 8), pady=4
        )
        ttk.Combobox(
            comparison_frame,
            textvariable=self.first_city,
            values=city_names,
            state="readonly",
        ).grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Label(comparison_frame, text="2つ目：").grid(
            row=1, column=0, sticky="w", padx=(0, 8), pady=4
        )
        ttk.Combobox(
            comparison_frame,
            textvariable=self.second_city,
            values=city_names,
            state="readonly",
        ).grid(row=1, column=1, sticky="ew", pady=4)
        ttk.Button(
            comparison_frame,
            text="気温を比較",
            command=self.compare_weather,
        ).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        ttk.Label(
            comparison_frame,
            textvariable=self.comparison_result,
            justify="left",
            wraplength=460,
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(8, 0))

    def show_weather(self):
        self.weather_result.set("")
        city = self.weather_city.get()
        if not city:
            self.weather_result.set("都市を選択してください。")
            return

        latitude, longitude = CITIES[city]
        try:
            weather = get_weather_data(latitude, longitude)
        except WeatherError as error:
            self.weather_result.set(f"エラー：{error}")
            return

        self.weather_result.set(
            f"{city}の天気\n"
            f"気温：{weather['temperature']} {weather['temperature_unit']}\n"
            f"湿度：{weather['humidity']} {weather['humidity_unit']}\n"
            f"対象時刻：{weather['time']}（日本時間）\n"
            "データ提供元：Open-Meteo"
        )

    def compare_weather(self):
        self.comparison_result.set("")
        first_city = self.first_city.get()
        second_city = self.second_city.get()
        if not first_city or not second_city:
            self.comparison_result.set("比較する2つの都市を選択してください。")
            return
        if first_city == second_city:
            self.comparison_result.set("異なる都市を選択してください。")
            return

        first_latitude, first_longitude = CITIES[first_city]
        second_latitude, second_longitude = CITIES[second_city]
        try:
            first_weather = get_weather_data(first_latitude, first_longitude)
            second_weather = get_weather_data(second_latitude, second_longitude)
        except WeatherError as error:
            self.comparison_result.set(f"エラー：{error}")
            return

        first_temperature = first_weather["temperature"]
        second_temperature = second_weather["temperature"]
        warmer_city, difference = compare_temperatures(
            first_temperature, second_temperature
        )
        result = [
            f"{first_city}：{first_temperature:.1f} "
            f"{first_weather['temperature_unit']}",
            f"{second_city}：{second_temperature:.1f} "
            f"{second_weather['temperature_unit']}",
        ]
        if warmer_city == "same":
            result.append("両都市の気温は同じです。")
        else:
            city_name = first_city if warmer_city == "first" else second_city
            result.append(
                f"{city_name}のほうが {difference:.1f} "
                f"{first_weather['temperature_unit']} 暖かいです。"
            )
        result.append("データ提供元：Open-Meteo")
        self.comparison_result.set("\n".join(result))


def main():
    root = tk.Tk()
    WeatherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
