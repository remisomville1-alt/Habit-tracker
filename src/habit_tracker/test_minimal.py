import flet as ft


def main(page: ft.Page):
    page.title = "Habit Tracker"
    # Simulation d'un format téléphone (type iPhone / Android standard)
    page.window.width = 390
    page.window.height = 844
    page.window.resizable = False
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 16

    content_area = ft.Container(expand=True)

    def render_today():
        return ft.Column(
            [
                ft.Text("Aujourd'hui", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Aucune habitude enregistrée pour le moment.", color=ft.Colors.GREY_600),
                ft.Divider(),
                ft.Text("Humeur du jour : — / 10", size=16),
                ft.Container(expand=True),
                ft.FilledButton(
                    "Ajouter une habitude",
                    icon=ft.Icons.ADD,
                    width=float("inf"),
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

    content_area.content = render_today()
    page.add(content_area)


if __name__ == "__main__":
    ft.run(main)