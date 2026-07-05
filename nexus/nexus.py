import reflex as rx
import random

mock_data = {
    "Bike": [
        {"provider": "Rapido", "price": 129, "eta": 4, "distance_km": 1.2},
        {"provider": "Uber", "price": 145, "eta": 5, "distance_km": 1.8},
        {"provider": "Ola", "price": 135, "eta": 6, "distance_km": 2.1},
    ],
    "Auto": [
        {"provider": "Ola", "price": 200, "eta": 6, "distance_km": 2.0},
        {"provider": "Uber", "price": 220, "eta": 7, "distance_km": 2.5},
        {"provider": "Rapido", "price": 210, "eta": 5, "distance_km": 1.5},
    ],
    "Car": [
        {"provider": "Uber", "price": 369, "eta": 8, "distance_km": 2.8},
        {"provider": "Ola", "price": 399, "eta": 9, "distance_km": 3.2},
        {"provider": "Rapido", "price": 420, "eta": 10, "distance_km": 3.6},
    ],
}

class State(rx.State):
    pickup: str = "Jubilee Hills"
    drop: str = "Hitech City"
    vehicle: str = "Bike"
    urgency_mode: bool = False
    results: list[dict] = []
    best_option: dict = {}
    searched: bool = False
    booked: bool = False
    ledger: list[dict] = []

    def set_pickup_value(self, value: str):
        self.pickup = value

    def set_drop_value(self, value: str):
        self.drop = value

    def set_vehicle_value(self, value: str):
        self.vehicle = value

    def toggle_urgency(self, value: bool):
        self.urgency_mode = value

    def search_routes(self):
        options = mock_data[self.vehicle]

        if self.urgency_mode:
            # Sort by nearest driver (distance), not price
            data = sorted(options, key=lambda x: x["distance_km"])
        else:
            # Normal mode: sort by cheapest price
            data = sorted(options, key=lambda x: x["price"])

        self.results = data
        self.best_option = data[0]
        self.searched = True
        self.booked = False

        # Urgency mode auto-books instantly, no manual confirm needed
        if self.urgency_mode:
            self.book_ride()

    def book_ride(self):
        self.booked = True
        self.ledger.append({
            "route": f"{self.pickup} → {self.drop}",
            "vehicle": self.vehicle,
            "provider": self.best_option["provider"],
            "cost": self.best_option["price"],
            "mode": "🚨 Urgency" if self.urgency_mode else "💰 Best Price",
        })

def index() -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.heading("Travel Preferences", size="5"),
            rx.text("Pickup"),
            rx.input(
                value=State.pickup,
                on_change=State.set_pickup_value,
            ),
            rx.text("Drop", margin_top="0.8em"),
            rx.input(
                value=State.drop,
                on_change=State.set_drop_value,
            ),
            rx.text("Vehicle Type", margin_top="0.8em"),
            rx.select(
                ["Bike", "Auto", "Car"],
                value=State.vehicle,
                on_change=State.set_vehicle_value,
                width="100%",
            ),
            rx.hstack(
                rx.text("🚨 Urgency Mode"),
                rx.switch(
                    checked=State.urgency_mode,
                    on_change=State.toggle_urgency,
                ),
                justify="between",
                width="100%",
                margin_top="1em",
                align_items="center",
            ),
            rx.cond(
                State.urgency_mode,
                rx.text(
                    "Books nearest available ride instantly, price is not the priority.",
                    size="1",
                    color="red",
                ),
            ),
            rx.button(
                rx.cond(State.urgency_mode, "🚨 Get Ride Now", "Search Routes"),
                on_click=State.search_routes,
                color_scheme=rx.cond(State.urgency_mode, "red", "green"),
                width="100%",
                margin_top="1em",
            ),
            width="280px",
            padding="1.5em",
            background="#1a1a2e",
            height="100vh",
            align_items="start",
        ),
        rx.center(
            rx.vstack(
                rx.heading("🔗 Nexus: The Intelligent Ride Hub", size="7"),
                rx.cond(
                    State.searched,
                    rx.vstack(
                        rx.cond(
                            State.urgency_mode,
                            rx.badge("🚨 Urgency Mode: Nearest Driver Booked!", color_scheme="red"),
                            rx.badge("✅ Routes optimized!", color_scheme="green"),
                        ),
                        rx.box(
                            rx.heading(
                                rx.cond(
                                    State.urgency_mode,
                                    "🏆 Nearest Available Ride",
                                    "🏆 Nexus Recommended Choice",
                                ),
                                size="4",
                            ),
                            rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell("Provider"),
                                        rx.table.column_header_cell("Price"),
                                        rx.table.column_header_cell("ETA"),
                                        rx.table.column_header_cell("Distance (km)"),
                                    )
                                ),
                                rx.table.body(
                                    rx.table.row(
                                        rx.table.cell(State.best_option["provider"]),
                                        rx.table.cell(State.best_option["price"]),
                                        rx.table.cell(State.best_option["eta"]),
                                        rx.table.cell(State.best_option["distance_km"]),
                                    )
                                ),
                            ),
                            padding="1em",
                            border_radius="12px",
                            background="#22223a",
                            margin_bottom="1em",
                            width="100%",
                        ),
                        rx.table.root(
                            rx.table.header(
                                rx.table.row(
                                    rx.table.column_header_cell("Provider"),
                                    rx.table.column_header_cell("Price"),
                                    rx.table.column_header_cell("ETA"),
                                    rx.table.column_header_cell("Distance (km)"),
                                )
                            ),
                            rx.table.body(
                                rx.foreach(
                                    State.results,
                                    lambda row: rx.table.row(
                                        rx.table.cell(row["provider"]),
                                        rx.table.cell(row["price"]),
                                        rx.table.cell(row["eta"]),
                                        rx.table.cell(row["distance_km"]),
                                    ),
                                )
                            ),
                            width="100%",
                        ),
                        rx.cond(
                            ~State.urgency_mode,
                            rx.button(
                                "Book Best Option",
                                on_click=State.book_ride,
                                color_scheme="green",
                                margin_top="1em",
                            ),
                        ),
                        rx.cond(
                            State.booked,
                            rx.callout(
                                "Booking confirmed via Nexus!",
                                color_scheme="green",
                                width="100%",
                            ),
                        ),
                        rx.cond(
                            State.ledger.length() > 0,
                            rx.vstack(
                                rx.divider(margin_y="1.5em"),
                                rx.heading("📜 Unified Commute Ledger", size="5"),
                                rx.table.root(
                                    rx.table.header(
                                        rx.table.row(
                                            rx.table.column_header_cell("Route"),
                                            rx.table.column_header_cell("Vehicle"),
                                            rx.table.column_header_cell("Provider"),
                                            rx.table.column_header_cell("Cost"),
                                            rx.table.column_header_cell("Mode"),
                                        )
                                    ),
                                    rx.table.body(
                                        rx.foreach(
                                            State.ledger,
                                            lambda row: rx.table.row(
                                                rx.table.cell(row["route"]),
                                                rx.table.cell(row["vehicle"]),
                                                rx.table.cell(row["provider"]),
                                                rx.table.cell(row["cost"]),
                                                rx.table.cell(row["mode"]),
                                            ),
                                        )
                                    ),
                                    width="100%",
                                ),
                                width="100%",
                                align_items="start",
                            ),
                        ),
                        align_items="start",
                        width="100%",
                    ),
                ),
                width="750px",
                align_items="start",
                padding_top="3em",
            ),
            width="100%",
        ),
        width="100%",
        spacing="0",
        background="#0d0d1a",
        min_height="100vh",
    )

app = rx.App()
app.add_page(index, title="Nexus")