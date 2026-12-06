import flet as ft
from .db import get_habits, init_db
from .habits.create_habit import create_habit

from habit_tracker.db import get_habits, init_db
from habit_tracker.habits.create_habit import create_habit


def main(page: ft.Page):
    page.title = "Habit Tracker2"
    # Simulation d'un format téléphone (type iPhone / Android standard)
    page.window.width = 390
    page.window.height = 844
    page.window.resizable = True
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 16

    content_area = ft.Container(expand=True)

    def open_add_habit_dialog():
        name_field = ft.TextField(label="Nom de l'habitude", autofocus=True)
        frequency_field = ft.Dropdown(
            label="Fréquence",
            value="daily",
            options=[
                ft.DropdownOption(key="daily", text="Quotidienne"),
                ft.DropdownOption(key="weekly_count", text="Par semaine"),
            ],
        )
        target_field = ft.TextField(
            label="Nombre de fois par semaine",
            keyboard_type=ft.KeyboardType.NUMBER,
            visible=False,
        )
        error_text = ft.Text(color=ft.Colors.RED)

        def on_frequency_change(_):
            target_field.visible = frequency_field.value == "weekly_count"
            error_text.value = ""
            page.update()

        def save_habit(_):
            name = name_field.value or ""
            if not name.strip():
                error_text.value = "Le nom de l'habitude est obligatoire."
                page.update()
                return

            frequency_type = frequency_field.value
            target_per_week = 1
            if frequency_type == "weekly_count":
                try:
                    target_per_week = int(target_field.value or "")
                    if target_per_week <= 0:
                        raise ValueError
                except ValueError:
                    error_text.value = (
                        "Entrez un entier positif pour le nombre par semaine."
                    )
                    page.update()
                    return

            try:
                create_habit(name, frequency_type or "", target_per_week)
            except ValueError as error:
                error_text.value = str(error)
                page.update()
                return

            page.pop_dialog()
            content_area.content = render_today()
            page.update()

        frequency_field.on_select = on_frequency_change
        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Ajouter une habitude"),
                content=ft.Column(
                    [name_field, frequency_field, target_field, error_text],
                    tight=True,
                ),
                actions=[
                    ft.TextButton("Annuler", on_click=lambda _: page.pop_dialog()),
                    ft.FilledButton("Ajouter", on_click=save_habit),
                ],
            )
        )

    def render_today():
        habits = get_habits()
        return ft.Column(
            [
                ft.Text("Aujourd'hui", size=24, weight=ft.FontWeight.BOLD),
                ft.Column(
                    [
                        ft.Text(
                            f"{habit['name']} — "
                            + (
                                "Quotidienne"
                                if habit["frequency_type"] == "daily"
                                else f"{habit['target_per_week']} fois par semaine"
                            )
                        )
                        for habit in habits
                    ],
                    spacing=8,
                )
                if habits
                else ft.Text(
                    "Aucune habitude enregistrée pour le moment.",
                    color=ft.Colors.GREY_600,
                ),
                ft.Divider(),
                ft.Text("Humeur du jour : — / 10", size=16),
                ft.Container(expand=True),
                ft.FilledButton(
                    "Ajouter une habitude",
                    icon=ft.Icons.ADD,
                    width=float("inf"),
                    on_click=lambda _: open_add_habit_dialog(),
                ),
            ],
            expand=True,
        )

    def render_stats():
        return ft.Column(
            [
                ft.Text("Statistiques", size=24, weight=ft.FontWeight.BOLD),
                ft.Container(
                    content=ft.Text("Graphique quotidien (vide)", color=ft.Colors.GREY_600),
                    alignment=ft.Alignment.CENTER,
                    height=180,
                    bgcolor=ft.Colors.GREY_100,
                    border_radius=12,
                ),
                ft.Container(
                    content=ft.Text("Matrice mensuelle : 4 semaines + bloc fin de mois", color=ft.Colors.GREY_600),
                    alignment=ft.Alignment.CENTER,
                    height=220,
                    bgcolor=ft.Colors.GREY_100,
                    border_radius=12,
                ),
            ],
            expand=True,
            spacing=16,
        )

    def render_report():
        return ft.Column(
            [
                ft.Text("Bilan mensuel", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Taux de réussite : — %", size=16),
                ft.Text("Humeur moyenne : — / 10", size=16),
            ],
            expand=True,
            spacing=12,
        )

    views = [render_today, render_stats, render_report]

    def on_nav_change(e):
        content_area.content = views[e.control.selected_index]()
        page.update()

    page.navigation_bar = ft.NavigationBar(
        selected_index=0,
        on_change=on_nav_change,
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.CHECK_CIRCLE_OUTLINE, label="Aujourd'hui"),
            ft.NavigationBarDestination(icon=ft.Icons.BAR_CHART, label="Stats"),
            ft.NavigationBarDestination(icon=ft.Icons.CALENDAR_MONTH, label="Bilan"),
        ],
    )

    init_db()
    content_area.content = render_today()
    page.add(content_area)


if __name__ == "__main__":
    ft.run(main)