from dataclasses import dataclass
from typing import List, Optional
import tkinter as tk
from tkinter import ttk, messagebox


@dataclass
class BoatItem:
    name: str
    weight_per_unit: float  # in pounds per individual item
    quantity: int  # number of this item
    volume_per_unit: Optional[float]  # in cubic feet per individual item, if applicable
    position_from_transom: float  # in feet
    category: str  # e.g., "engine", "fuel", "fresh_water", "grey_water", "black_water", "hull"

    @property
    def total_weight(self) -> float:
        """Calculate total weight for all units of this item"""
        return self.weight_per_unit * self.quantity

    @property
    def total_volume(self) -> Optional[float]:
        """Calculate total volume for all units of this item"""
        if self.volume_per_unit is None:
            return None
        return self.volume_per_unit * self.quantity


@dataclass
class BatteryBank:
    name: str
    batteries_per_bank: int
    weight_per_battery: float  # in pounds
    position_from_transom: float  # in feet

    @property
    def total_weight(self) -> float:
        """Calculate total weight for the entire battery bank"""
        return self.batteries_per_bank * self.weight_per_battery


@dataclass
class Trailer:
    overall_length: float  # in feet
    weight: float  # in pounds
    tongue_to_front_axle: float  # in feet
    axle_distances: List[float]  # distances between consecutive axles in feet

    @property
    def number_of_axles(self) -> int:
        """Number of axles on the trailer"""
        return len(self.axle_distances) + 1

    @property
    def axle_positions(self) -> List[float]:
        """Calculate positions of each axle from tongue"""
        positions = [self.tongue_to_front_axle]  # First axle position

        current_position = self.tongue_to_front_axle
        for distance in self.axle_distances:
            current_position += distance
            positions.append(current_position)

        return positions

    @property
    def center_of_gravity(self) -> float:
        """Calculate trailer CG from tongue (assuming uniform weight distribution)"""
        return self.overall_length / 2.0


class BoatCalculatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Boat Weight Calculator")
        self.root.geometry("1400x700")

        # Create main frame
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Title
        title_label = ttk.Label(main_frame, text="Boat Configuration", font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 20))

        # Horizontal layout frame
        config_frame = ttk.Frame(main_frame)
        config_frame.pack(fill=tk.X, pady=(0, 20))

        # Initialize dynamic field storage
        self.outboard_entries = []
        self.fuel_entries = []
        self.fresh_entries = []
        self.grey_entries = []
        self.black_entries = []
        self.battery_bank_entries = []

        # Hull Weight & Length (Column 0)
        self.hull_frame = ttk.LabelFrame(config_frame, text="Hull Specifications", padding="10")
        self.hull_frame.grid(row=0, column=0, padx=5, sticky=tk.N+tk.S)

        ttk.Label(self.hull_frame, text="Boat Length (feet):").pack()
        self.boat_length = tk.StringVar()
        ttk.Entry(self.hull_frame, textvariable=self.boat_length, width=12).pack(pady=5)

        ttk.Label(self.hull_frame, text="Dry Hull Weight (lbs):").pack()
        self.hull_weight = tk.StringVar()
        ttk.Entry(self.hull_frame, textvariable=self.hull_weight, width=12).pack(pady=5)

        # Outboards (Column 1)
        self.outboard_frame = ttk.LabelFrame(config_frame, text="Outboard Engines", padding="10")
        self.outboard_frame.grid(row=0, column=1, padx=5, sticky=tk.N+tk.S)

        ttk.Label(self.outboard_frame, text="Number of Outboards:").pack()
        self.outboard_count = tk.StringVar(value="1")
        outboard_dropdown = ttk.Combobox(self.outboard_frame, textvariable=self.outboard_count,
                                       values=["0", "1", "2", "3", "4"], width=10, state="readonly")
        outboard_dropdown.pack(pady=5)
        outboard_dropdown.bind("<<ComboboxSelected>>", lambda e: self.update_outboard_fields())

        self.outboard_fields_frame = ttk.Frame(self.outboard_frame)
        self.outboard_fields_frame.pack(fill=tk.BOTH, expand=True)

        # Fuel Tanks (Column 2)
        self.fuel_frame = ttk.LabelFrame(config_frame, text="Fuel Tanks", padding="10")
        self.fuel_frame.grid(row=0, column=2, padx=5, sticky=tk.N+tk.S)

        ttk.Label(self.fuel_frame, text="Number of Fuel Tanks:").pack()
        self.fuel_count = tk.StringVar(value="1")
        fuel_dropdown = ttk.Combobox(self.fuel_frame, textvariable=self.fuel_count,
                                   values=["0", "1", "2", "3", "4"], width=10, state="readonly")
        fuel_dropdown.pack(pady=5)
        fuel_dropdown.bind("<<ComboboxSelected>>", lambda e: self.update_fuel_fields())

        self.fuel_fields_frame = ttk.Frame(self.fuel_frame)
        self.fuel_fields_frame.pack(fill=tk.BOTH, expand=True)

        # Fresh Water Tanks (Column 3)
        self.fresh_frame = ttk.LabelFrame(config_frame, text="Fresh Water Tanks", padding="10")
        self.fresh_frame.grid(row=0, column=3, padx=5, sticky=tk.N+tk.S)

        ttk.Label(self.fresh_frame, text="Number of Fresh Water Tanks:").pack()
        self.fresh_count = tk.StringVar(value="0")
        fresh_dropdown = ttk.Combobox(self.fresh_frame, textvariable=self.fresh_count,
                                    values=["0", "1", "2", "3"], width=10, state="readonly")
        fresh_dropdown.pack(pady=5)
        fresh_dropdown.bind("<<ComboboxSelected>>", lambda e: self.update_fresh_fields())

        self.fresh_fields_frame = ttk.Frame(self.fresh_frame)
        self.fresh_fields_frame.pack(fill=tk.BOTH, expand=True)

        # Grey Water Tanks (Column 4)
        self.grey_frame = ttk.LabelFrame(config_frame, text="Grey Water Tanks", padding="10")
        self.grey_frame.grid(row=0, column=4, padx=5, sticky=tk.N+tk.S)

        ttk.Label(self.grey_frame, text="Number of Grey Water Tanks:").pack()
        self.grey_count = tk.StringVar(value="0")
        grey_dropdown = ttk.Combobox(self.grey_frame, textvariable=self.grey_count,
                                   values=["0", "1", "2"], width=10, state="readonly")
        grey_dropdown.pack(pady=5)
        grey_dropdown.bind("<<ComboboxSelected>>", lambda e: self.update_grey_fields())

        self.grey_fields_frame = ttk.Frame(self.grey_frame)
        self.grey_fields_frame.pack(fill=tk.BOTH, expand=True)

        # Black Water Tanks (Column 5)
        self.black_frame = ttk.LabelFrame(config_frame, text="Black Water Tanks", padding="10")
        self.black_frame.grid(row=0, column=5, padx=5, sticky=tk.N+tk.S)

        ttk.Label(self.black_frame, text="Number of Black Water Tanks:").pack()
        self.black_count = tk.StringVar(value="0")
        black_dropdown = ttk.Combobox(self.black_frame, textvariable=self.black_count,
                                    values=["0", "1", "2"], width=10, state="readonly")
        black_dropdown.pack(pady=5)
        black_dropdown.bind("<<ComboboxSelected>>", lambda e: self.update_black_fields())

        self.black_fields_frame = ttk.Frame(self.black_frame)
        self.black_fields_frame.pack(fill=tk.BOTH, expand=True)

        # Battery Banks (Column 6)
        self.battery_frame = ttk.LabelFrame(config_frame, text="Battery Banks", padding="10")
        self.battery_frame.grid(row=0, column=6, padx=5, sticky=tk.N+tk.S)

        ttk.Label(self.battery_frame, text="Number of Battery Banks:").pack()
        self.battery_bank_count = tk.StringVar(value="1")
        battery_dropdown = ttk.Combobox(self.battery_frame, textvariable=self.battery_bank_count,
                                      values=["0", "1", "2", "3", "4"], width=10, state="readonly")
        battery_dropdown.pack(pady=5)
        battery_dropdown.bind("<<ComboboxSelected>>", lambda e: self.update_battery_fields())

        self.battery_fields_frame = ttk.Frame(self.battery_frame)
        self.battery_fields_frame.pack(fill=tk.BOTH, expand=True)

        # Initialize fields with default values
        self.update_outboard_fields()
        self.update_fuel_fields()
        self.update_fresh_fields()
        self.update_grey_fields()
        self.update_black_fields()
        self.update_battery_fields()

        # Trailer Configuration Section
        trailer_section = ttk.LabelFrame(main_frame, text="Trailer Configuration", padding="10")
        trailer_section.pack(fill=tk.X, pady=(20, 10))

        trailer_config_frame = ttk.Frame(trailer_section)
        trailer_config_frame.pack(fill=tk.X)

        # Trailer Length
        trailer_length_frame = ttk.LabelFrame(trailer_config_frame, text="Trailer Length", padding="10")
        trailer_length_frame.grid(row=0, column=0, padx=5, sticky=tk.N+tk.S)

        ttk.Label(trailer_length_frame, text="Overall Length (feet):").pack()
        self.trailer_length = tk.StringVar()
        ttk.Entry(trailer_length_frame, textvariable=self.trailer_length, width=12).pack(pady=5)

        ttk.Label(trailer_length_frame, text="Trailer Weight (lbs):").pack()
        self.trailer_weight = tk.StringVar()
        ttk.Entry(trailer_length_frame, textvariable=self.trailer_weight, width=12).pack(pady=5)

        # Axle Configuration
        axle_frame = ttk.LabelFrame(trailer_config_frame, text="Axle Configuration", padding="10")
        axle_frame.grid(row=0, column=1, padx=5, sticky=tk.N+tk.S)

        ttk.Label(axle_frame, text="Number of Axles:").pack()
        self.axle_count = tk.StringVar(value="1")
        axle_dropdown = ttk.Combobox(axle_frame, textvariable=self.axle_count,
                                   values=["1", "2", "3"], width=10, state="readonly")
        axle_dropdown.pack(pady=5)
        axle_dropdown.bind("<<ComboboxSelected>>", lambda e: self.update_axle_fields())

        self.axle_fields_frame = ttk.Frame(axle_frame)
        self.axle_fields_frame.pack(fill=tk.BOTH, expand=True)

        # Tongue Configuration
        tongue_frame = ttk.LabelFrame(trailer_config_frame, text="Tongue Configuration", padding="10")
        tongue_frame.grid(row=0, column=2, padx=5, sticky=tk.N+tk.S)

        ttk.Label(tongue_frame, text="Tongue to Front Axle (feet):").pack()
        self.tongue_to_front_axle = tk.StringVar()
        ttk.Entry(tongue_frame, textvariable=self.tongue_to_front_axle, width=12).pack(pady=5)

        ttk.Label(tongue_frame, text="Boat CG to Fulcrum (feet):").pack()
        self.boat_cg_to_fulcrum = tk.StringVar()
        ttk.Entry(tongue_frame, textvariable=self.boat_cg_to_fulcrum, width=12).pack(pady=5)

        # Initialize axle fields
        self.axle_distance_entries = []
        self.update_axle_fields()

        # Button Frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=(20, 10))

        # Reset Button
        reset_button = ttk.Button(button_frame, text="Reset",
                                command=self.reset_fields)
        reset_button.pack(side=tk.LEFT, padx=(0, 20))

        # Calculate Button
        calc_button = ttk.Button(button_frame, text="Calculate",
                               command=self.calculate_weights)
        calc_button.pack(side=tk.RIGHT, padx=(20, 0))

        # Results
        self.results_text = tk.Text(main_frame, height=12, width=150)
        self.results_text.pack(fill=tk.BOTH, expand=True)

    def clear_frame(self, frame):
        """Clear all widgets from a frame"""
        for widget in frame.winfo_children():
            widget.destroy()

    def update_outboard_fields(self):
        """Update outboard input fields based on count"""
        self.clear_frame(self.outboard_fields_frame)
        self.outboard_entries = []

        count = int(self.outboard_count.get())
        if count > 0:
            ttk.Label(self.outboard_fields_frame, text="Weight per Outboard (lbs):").pack(pady=2)
            weight_var = tk.StringVar()
            ttk.Entry(self.outboard_fields_frame, textvariable=weight_var, width=12).pack(pady=2)

            ttk.Label(self.outboard_fields_frame, text="Distance from Transom (ft):").pack(pady=2)
            distance_var = tk.StringVar()
            ttk.Entry(self.outboard_fields_frame, textvariable=distance_var, width=12).pack(pady=2)

            self.outboard_entries.append((weight_var, distance_var))

    def update_fuel_fields(self):
        """Update fuel tank input fields based on count"""
        self.clear_frame(self.fuel_fields_frame)
        self.fuel_entries = []

        count = int(self.fuel_count.get())
        for i in range(count):
            ttk.Label(self.fuel_fields_frame, text=f"Tank {i+1} Volume (gal):").pack(pady=2)
            volume_var = tk.StringVar()
            ttk.Entry(self.fuel_fields_frame, textvariable=volume_var, width=12).pack(pady=2)

            ttk.Label(self.fuel_fields_frame, text=f"Distance from Transom (ft):").pack(pady=2)
            distance_var = tk.StringVar()
            ttk.Entry(self.fuel_fields_frame, textvariable=distance_var, width=12).pack(pady=2)

            self.fuel_entries.append((volume_var, distance_var))

    def update_fresh_fields(self):
        """Update fresh water tank input fields based on count"""
        self.clear_frame(self.fresh_fields_frame)
        self.fresh_entries = []

        count = int(self.fresh_count.get())
        for i in range(count):
            ttk.Label(self.fresh_fields_frame, text=f"Tank {i+1} Volume (gal):").pack(pady=2)
            volume_var = tk.StringVar()
            ttk.Entry(self.fresh_fields_frame, textvariable=volume_var, width=12).pack(pady=2)

            ttk.Label(self.fresh_fields_frame, text=f"Distance from Transom (ft):").pack(pady=2)
            distance_var = tk.StringVar()
            ttk.Entry(self.fresh_fields_frame, textvariable=distance_var, width=12).pack(pady=2)

            self.fresh_entries.append((volume_var, distance_var))

    def update_grey_fields(self):
        """Update grey water tank input fields based on count"""
        self.clear_frame(self.grey_fields_frame)
        self.grey_entries = []

        count = int(self.grey_count.get())
        for i in range(count):
            ttk.Label(self.grey_fields_frame, text=f"Tank {i+1} Volume (gal):").pack(pady=2)
            volume_var = tk.StringVar()
            ttk.Entry(self.grey_fields_frame, textvariable=volume_var, width=12).pack(pady=2)

            ttk.Label(self.grey_fields_frame, text=f"Distance from Transom (ft):").pack(pady=2)
            distance_var = tk.StringVar()
            ttk.Entry(self.grey_fields_frame, textvariable=distance_var, width=12).pack(pady=2)

            self.grey_entries.append((volume_var, distance_var))

    def update_black_fields(self):
        """Update black water tank input fields based on count"""
        self.clear_frame(self.black_fields_frame)
        self.black_entries = []

        count = int(self.black_count.get())
        for i in range(count):
            ttk.Label(self.black_fields_frame, text=f"Tank {i+1} Volume (gal):").pack(pady=2)
            volume_var = tk.StringVar()
            ttk.Entry(self.black_fields_frame, textvariable=volume_var, width=12).pack(pady=2)

            ttk.Label(self.black_fields_frame, text=f"Distance from Transom (ft):").pack(pady=2)
            distance_var = tk.StringVar()
            ttk.Entry(self.black_fields_frame, textvariable=distance_var, width=12).pack(pady=2)

            self.black_entries.append((volume_var, distance_var))

    def update_battery_fields(self):
        """Update battery bank input fields based on count"""
        self.clear_frame(self.battery_fields_frame)
        self.battery_bank_entries = []

        count = int(self.battery_bank_count.get())
        for i in range(count):
            ttk.Label(self.battery_fields_frame, text=f"Bank {i+1} - Batteries:").pack(pady=2)
            batt_count_var = tk.StringVar()
            ttk.Entry(self.battery_fields_frame, textvariable=batt_count_var, width=12).pack(pady=2)

            ttk.Label(self.battery_fields_frame, text=f"Bank {i+1} - Weight/Batt:").pack(pady=2)
            batt_weight_var = tk.StringVar()
            ttk.Entry(self.battery_fields_frame, textvariable=batt_weight_var, width=12).pack(pady=2)

            ttk.Label(self.battery_fields_frame, text=f"Distance from Transom (ft):").pack(pady=2)
            distance_var = tk.StringVar()
            ttk.Entry(self.battery_fields_frame, textvariable=distance_var, width=12).pack(pady=2)

            self.battery_bank_entries.append((batt_count_var, batt_weight_var, distance_var))

    def update_axle_fields(self):
        """Update axle distance input fields based on axle count"""
        self.clear_frame(self.axle_fields_frame)
        self.axle_distance_entries = []

        count = int(self.axle_count.get())
        if count > 1:
            for i in range(count - 1):
                ttk.Label(self.axle_fields_frame, text=f"Axle {i+1} to Axle {i+2} (feet):").pack(pady=2)
                var = tk.StringVar()
                entry = ttk.Entry(self.axle_fields_frame, textvariable=var, width=12)
                entry.pack(pady=2)
                self.axle_distance_entries.append(var)

    def reset_fields(self):
        """Reset all input fields with confirmation"""
        if messagebox.askyesno("Reset Confirmation", "Are you sure you want to reset all fields?"):
            # Reset all dropdowns to default
            self.outboard_count.set("1")
            self.fuel_count.set("1")
            self.fresh_count.set("0")
            self.grey_count.set("0")
            self.black_count.set("0")
            self.battery_bank_count.set("1")

            # Clear hull specifications
            self.boat_length.set("")
            self.hull_weight.set("")

            # Clear trailer specifications
            self.trailer_length.set("")
            self.trailer_weight.set("")
            self.tongue_to_front_axle.set("")
            self.boat_cg_to_fulcrum.set("")
            self.axle_count.set("1")

            # Update all fields to reset their contents
            self.update_outboard_fields()
            self.update_fuel_fields()
            self.update_fresh_fields()
            self.update_grey_fields()
            self.update_black_fields()
            self.update_battery_fields()
            self.update_axle_fields()

            # Clear results
            self.results_text.delete(1.0, tk.END)

    def next_to_measurements(self):
        """Move to measurement pages for each item"""
        # First validate that required fields are filled
        items_to_measure = []

        # Hull weight doesn't need measurement - skip

        # Check outboards
        if self.outboard_entries and self.outboard_entries[0].get():
            try:
                weight = float(self.outboard_entries[0].get())
                count = int(self.outboard_count.get())
                if weight > 0 and count > 0:
                    items_to_measure.append((f"Outboard Engines ({count})", "outboard"))
            except ValueError:
                pass

        # Check tanks
        for i, volume_var in enumerate(self.fuel_entries):
            if volume_var.get():
                try:
                    volume = float(volume_var.get())
                    if volume > 0:
                        items_to_measure.append((f"Fuel Tank {i+1}", "fuel"))
                except ValueError:
                    pass

        for i, volume_var in enumerate(self.fresh_entries):
            if volume_var.get():
                try:
                    volume = float(volume_var.get())
                    if volume > 0:
                        items_to_measure.append((f"Fresh Water Tank {i+1}", "fresh"))
                except ValueError:
                    pass

        for i, volume_var in enumerate(self.grey_entries):
            if volume_var.get():
                try:
                    volume = float(volume_var.get())
                    if volume > 0:
                        items_to_measure.append((f"Grey Water Tank {i+1}", "grey"))
                except ValueError:
                    pass

        for i, volume_var in enumerate(self.black_entries):
            if volume_var.get():
                try:
                    volume = float(volume_var.get())
                    if volume > 0:
                        items_to_measure.append((f"Black Water Tank {i+1}", "black"))
                except ValueError:
                    pass

        # Check battery banks
        for i, (batt_count_var, batt_weight_var) in enumerate(self.battery_bank_entries):
            if batt_count_var.get() and batt_weight_var.get():
                try:
                    batt_count = int(batt_count_var.get())
                    batt_weight = float(batt_weight_var.get())
                    if batt_count > 0 and batt_weight > 0:
                        items_to_measure.append((f"Battery Bank {i+1}", "battery"))
                except ValueError:
                    pass

        if not items_to_measure:
            messagebox.showwarning("No Items", "Please enter at least one item with weight/volume before proceeding.")
            return

        # Check if trailer is configured
        if (self.trailer_length.get() and self.trailer_weight.get() and
            self.tongue_to_front_axle.get()):
            # Add boat CG to fulcrum measurement to the list
            items_to_measure.append(("Boat CG to Trailer Fulcrum", "boat_cg_to_fulcrum"))

        # Open measurement windows
        self.open_measurement_pages(items_to_measure)

    def open_measurement_pages(self, items_to_measure):
        """Open measurement pages for each item"""
        self.measurement_data = {}
        self.current_measurement_index = 0
        self.items_to_measure = items_to_measure

        if items_to_measure:
            self.show_measurement_page()

    def show_measurement_page(self):
        """Show measurement page for current item"""
        if self.current_measurement_index >= len(self.items_to_measure):
            # All measurements complete, calculate results
            self.calculate_weights()
            return

        item_name, item_type = self.items_to_measure[self.current_measurement_index]

        # Create measurement window
        measurement_window = tk.Toplevel(self.root)
        measurement_window.title(f"Measure {item_name}")
        measurement_window.geometry("400x300")
        measurement_window.grab_set()  # Make modal

        # Title - different instruction for different item types
        if item_type == "outboard":
            instruction_text = f"Measure distance from transom AWAY from boat to {item_name}"
        elif item_type == "boat_cg_to_fulcrum":
            instruction_text = f"Measure distance from boat's center of gravity to trailer fulcrum (axle center)"
        else:
            instruction_text = f"Measure distance from transom TOWARDS boat to {item_name}"

        title_label = ttk.Label(measurement_window, text=instruction_text,
                               font=("Arial", 12, "bold"), wraplength=350)
        title_label.pack(pady=20)

        # Distance input
        distance_frame = ttk.Frame(measurement_window)
        distance_frame.pack(pady=20)

        ttk.Label(distance_frame, text="Distance:").pack()
        distance_var = tk.StringVar()
        distance_entry = ttk.Entry(distance_frame, textvariable=distance_var, width=15)
        distance_entry.pack(pady=5)
        distance_entry.focus()

        # Unit selection (inches/feet toggle)
        unit_frame = ttk.Frame(measurement_window)
        unit_frame.pack(pady=10)

        self.current_unit = tk.StringVar(value="inches")

        inches_check = ttk.Checkbutton(unit_frame, text="Inches", variable=self.current_unit,
                                     onvalue="inches", offvalue="",
                                     command=lambda: self.toggle_unit("inches"))
        inches_check.pack(side=tk.LEFT, padx=10)

        feet_check = ttk.Checkbutton(unit_frame, text="Feet", variable=self.current_unit,
                                   onvalue="feet", offvalue="",
                                   command=lambda: self.toggle_unit("feet"))
        feet_check.pack(side=tk.LEFT, padx=10)

        # Initially select inches
        inches_check.state(['selected'])

        # Buttons
        button_frame = ttk.Frame(measurement_window)
        button_frame.pack(pady=30)

        def save_measurement():
            try:
                distance = float(distance_var.get())
                if distance <= 0:
                    messagebox.showerror("Invalid Input", "Distance must be greater than 0")
                    return

                # Convert to feet if in inches
                if self.current_unit.get() == "inches":
                    distance = distance / 12.0

                # For outboards, make distance negative since they're behind the transom
                item_name_parts = item_name.split()
                if "Outboard" in item_name:
                    distance = -distance

                self.measurement_data[item_name] = distance
                measurement_window.destroy()
                self.current_measurement_index += 1
                self.show_measurement_page()

            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid number for distance")

        ttk.Button(button_frame, text="Save & Next", command=save_measurement).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Cancel", command=measurement_window.destroy).pack(side=tk.LEFT, padx=10)

    def toggle_unit(self, selected_unit):
        """Toggle between inches and feet units"""
        self.current_unit.set(selected_unit)

    def calculate_tongue_weight(self, boat_weight, boat_cg, trailer, measurement_data):
        """Calculate tongue weight using lever principle with measured boat CG to fulcrum distance"""

        # Get the measured distance from boat CG to trailer fulcrum
        boat_cg_to_fulcrum = measurement_data.get("Boat CG to Trailer Fulcrum", None)

        if boat_cg_to_fulcrum is None:
            # Fallback to estimated positioning if no measurement
            boat_transom_on_trailer = trailer.center_of_gravity
            boat_cg_from_tongue = boat_transom_on_trailer + boat_cg
            trailer_cg_from_tongue = trailer.center_of_gravity
            combined_cg_from_tongue = ((boat_weight * boat_cg_from_tongue) + (trailer.weight * trailer_cg_from_tongue)) / (boat_weight + trailer.weight)

            # Calculate fulcrum position
            axle_positions = trailer.axle_positions
            fulcrum_position = sum(axle_positions) / len(axle_positions)

            # Simple lever calculation
            if fulcrum_position > 0:
                tongue_weight = (boat_weight + trailer.weight) * (combined_cg_from_tongue - fulcrum_position) / fulcrum_position
            else:
                tongue_weight = 0
        else:
            # Use actual measured distance from boat CG to fulcrum
            total_weight = boat_weight + trailer.weight

            # Calculate fulcrum position from tongue
            axle_positions = trailer.axle_positions
            fulcrum_from_tongue = sum(axle_positions) / len(axle_positions)

            # Calculate boat CG position from tongue using measured distance to fulcrum
            boat_cg_from_tongue = fulcrum_from_tongue + boat_cg_to_fulcrum

            # Calculate trailer CG from tongue
            trailer_cg_from_tongue = trailer.center_of_gravity

            # Combined system CG from tongue
            combined_cg_from_tongue = ((boat_weight * boat_cg_from_tongue) + (trailer.weight * trailer_cg_from_tongue)) / total_weight

            # Lever calculation: moments about fulcrum = 0
            # tongue_weight * fulcrum_from_tongue = (total_weight - tongue_weight) * (combined_cg_from_tongue - fulcrum_from_tongue)
            # Solving: tongue_weight = total_weight * (combined_cg_from_tongue - fulcrum_from_tongue) / fulcrum_from_tongue

            if fulcrum_from_tongue > 0:
                tongue_weight = total_weight * (combined_cg_from_tongue - fulcrum_from_tongue) / fulcrum_from_tongue
            else:
                tongue_weight = 0

        return max(0, min(tongue_weight, total_weight))  # Ensure between 0 and total weight

    def calculate_weights(self):
        try:
            items = []
            battery_banks = []
            trailer = None

            # Use measurement data if available, otherwise use default positions
            measurement_data = getattr(self, 'measurement_data', {})

            # Create trailer object if trailer data is provided
            if (self.trailer_length.get() and self.trailer_weight.get() and
                self.tongue_to_front_axle.get()):
                try:
                    trailer_length = float(self.trailer_length.get())
                    trailer_weight = float(self.trailer_weight.get())
                    tongue_to_front = float(self.tongue_to_front_axle.get())

                    # Get axle distances
                    axle_distances = []
                    for distance_var in self.axle_distance_entries:
                        if distance_var.get():
                            axle_distances.append(float(distance_var.get()))

                    trailer = Trailer(trailer_length, trailer_weight, tongue_to_front, axle_distances)
                except ValueError:
                    trailer = None

            # Hull - CG at center of boat length
            if self.hull_weight.get() and self.boat_length.get():
                hull_wt = float(self.hull_weight.get())
                boat_length = float(self.boat_length.get())
                if hull_wt > 0 and boat_length > 0:
                    # Hull CG is at the center of the boat (half the length from transom)
                    hull_position = boat_length / 2.0
                    items.append(BoatItem("Boat Hull", hull_wt, 1, None, hull_position, "hull"))

            # Outboards - common weight for all
            if self.outboard_entries and len(self.outboard_entries[0]) == 2:
                weight_var, distance_var = self.outboard_entries[0]
                if weight_var.get() and distance_var.get():
                    outboard_count = int(self.outboard_count.get())
                    weight = float(weight_var.get())
                    distance = float(distance_var.get())
                    if weight > 0 and outboard_count > 0:
                        # Outboards are behind transom (negative distance)
                        outboard_position = -abs(distance)
                        items.append(BoatItem("Outboard Engines", weight, outboard_count, None, outboard_position, "engine"))

            # Fuel tanks - individual volumes
            for i, (volume_var, distance_var) in enumerate(self.fuel_entries):
                if volume_var.get() and distance_var.get():
                    volume = float(volume_var.get())
                    distance = float(distance_var.get())
                    if volume > 0:
                        fuel_wt = volume * 6.3  # Fuel weight: 6.3 lbs/gallon
                        tank_name = f"Fuel Tank {i+1}"
                        items.append(BoatItem(f"{tank_name} (Full)", fuel_wt, 1, volume, distance, "fuel"))

            # Fresh water tanks - individual volumes
            for i, (volume_var, distance_var) in enumerate(self.fresh_entries):
                if volume_var.get() and distance_var.get():
                    volume = float(volume_var.get())
                    distance = float(distance_var.get())
                    if volume > 0:
                        water_wt = volume * 8.34  # Water weight: 8.34 lbs/gallon
                        tank_name = f"Fresh Water Tank {i+1}"
                        items.append(BoatItem(f"{tank_name} (Full)", water_wt, 1, volume, distance, "fresh_water"))

            # Grey water tanks - individual volumes
            for i, (volume_var, distance_var) in enumerate(self.grey_entries):
                if volume_var.get() and distance_var.get():
                    volume = float(volume_var.get())
                    distance = float(distance_var.get())
                    if volume > 0:
                        water_wt = volume * 8.34  # Water weight: 8.34 lbs/gallon
                        tank_name = f"Grey Water Tank {i+1}"
                        items.append(BoatItem(f"{tank_name} (Full)", water_wt, 1, volume, distance, "grey_water"))

            # Black water tanks - individual volumes
            for i, (volume_var, distance_var) in enumerate(self.black_entries):
                if volume_var.get() and distance_var.get():
                    volume = float(volume_var.get())
                    distance = float(distance_var.get())
                    if volume > 0:
                        water_wt = volume * 8.34  # Water weight: 8.34 lbs/gallon
                        tank_name = f"Black Water Tank {i+1}"
                        items.append(BoatItem(f"{tank_name} (Full)", water_wt, 1, volume, distance, "black_water"))

            # Battery banks - individual configurations
            for i, (batt_count_var, batt_weight_var, distance_var) in enumerate(self.battery_bank_entries):
                if batt_count_var.get() and batt_weight_var.get() and distance_var.get():
                    batt_count = int(batt_count_var.get())
                    batt_weight = float(batt_weight_var.get())
                    distance = float(distance_var.get())
                    if batt_count > 0 and batt_weight > 0:
                        bank_name = f"Battery Bank {i+1}"
                        battery_banks.append(BatteryBank(bank_name, batt_count, batt_weight, distance))

            # Calculate boat results and categorize weights
            boat_weight = sum(item.total_weight for item in items) + sum(bank.total_weight for bank in battery_banks)
            boat_moment = sum(item.total_weight * item.position_from_transom for item in items) + sum(bank.total_weight * bank.position_from_transom for bank in battery_banks)
            boat_cg = boat_moment / boat_weight if boat_weight > 0 else 0

            # Calculate combined boat + trailer if trailer is configured
            if trailer:
                total_weight = boat_weight + trailer.weight
                # Need to determine boat position on trailer to calculate tongue weight
                # For now, assume boat transom is positioned at trailer CG for initial calculation
                trailer_cg_from_tongue = trailer.center_of_gravity
                combined_moment = boat_moment + (trailer.weight * trailer_cg_from_tongue)
                combined_cg = combined_moment / total_weight if total_weight > 0 else 0

                # Calculate tongue weight using lever principle
                # Get boat CG to fulcrum distance from input field
                if self.boat_cg_to_fulcrum.get():
                    boat_cg_to_fulcrum_distance = float(self.boat_cg_to_fulcrum.get())
                    measurement_data = {"Boat CG to Trailer Fulcrum": boat_cg_to_fulcrum_distance}
                else:
                    measurement_data = {}

                tongue_weight = self.calculate_tongue_weight(boat_weight, boat_cg, trailer, measurement_data)
            else:
                total_weight = boat_weight
                combined_cg = boat_cg
                tongue_weight = None

            # Categorize weights by type
            hull_weight = sum(item.total_weight for item in items if item.category == "hull")
            outboard_weight = sum(item.total_weight for item in items if item.category == "engine")
            fuel_weight = sum(item.total_weight for item in items if item.category == "fuel")
            fresh_weight = sum(item.total_weight for item in items if item.category == "fresh_water")
            grey_weight = sum(item.total_weight for item in items if item.category == "grey_water")
            black_weight = sum(item.total_weight for item in items if item.category == "black_water")
            battery_weight = sum(bank.total_weight for bank in battery_banks)

            # Display results
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, "BOAT & TRAILER WEIGHT CALCULATION RESULTS\n")
            self.results_text.insert(tk.END, "=" * 50 + "\n\n")

            # Boat weight breakdown
            self.results_text.insert(tk.END, f"BOAT WEIGHT: {boat_weight:.1f} lbs\n")
            if hull_weight > 0:
                self.results_text.insert(tk.END, f"  Hull Weight: {hull_weight:.1f} lbs\n")
            if outboard_weight > 0:
                self.results_text.insert(tk.END, f"  Total Outboard Weight: {outboard_weight:.1f} lbs\n")
            if fuel_weight > 0:
                self.results_text.insert(tk.END, f"  Total Fuel Weight: {fuel_weight:.1f} lbs\n")
            if fresh_weight > 0:
                self.results_text.insert(tk.END, f"  Total Fresh Water Weight: {fresh_weight:.1f} lbs\n")
            if grey_weight > 0:
                self.results_text.insert(tk.END, f"  Total Grey Water Weight: {grey_weight:.1f} lbs\n")
            if black_weight > 0:
                self.results_text.insert(tk.END, f"  Total Black Water Weight: {black_weight:.1f} lbs\n")
            if battery_weight > 0:
                self.results_text.insert(tk.END, f"  Total Battery Weight: {battery_weight:.1f} lbs\n")

            self.results_text.insert(tk.END, f"\nBoat CG: {boat_cg:.2f} feet from transom\n\n")

            # Trailer information if configured
            if trailer:
                self.results_text.insert(tk.END, f"TRAILER WEIGHT: {trailer.weight:.1f} lbs\n")
                self.results_text.insert(tk.END, f"Trailer Length: {trailer.overall_length:.1f} feet\n")
                self.results_text.insert(tk.END, f"Number of Axles: {trailer.number_of_axles}\n")
                self.results_text.insert(tk.END, f"Axle Positions from Tongue: {', '.join(f'{pos:.1f}ft' for pos in trailer.axle_positions)}\n")
                self.results_text.insert(tk.END, f"Trailer CG: {trailer.center_of_gravity:.2f} feet from tongue\n\n")

                self.results_text.insert(tk.END, f"COMBINED TOTAL WEIGHT: {total_weight:.1f} lbs\n")
                self.results_text.insert(tk.END, f"Combined CG: {combined_cg:.2f} feet from reference point\n\n")

                # Tongue weight calculation
                if tongue_weight is not None:
                    tongue_percentage = (tongue_weight / total_weight) * 100
                    self.results_text.insert(tk.END, f"TONGUE WEIGHT: {tongue_weight:.1f} lbs ({tongue_percentage:.1f}% of total)\n")

                    # Tongue weight recommendations
                    if tongue_percentage < 10:
                        self.results_text.insert(tk.END, "⚠️  WARNING: Tongue weight too low - may cause trailer sway\n")
                    elif tongue_percentage > 15:
                        self.results_text.insert(tk.END, "⚠️  WARNING: Tongue weight too high - may overload hitch\n")
                    else:
                        self.results_text.insert(tk.END, "✅ Tongue weight within recommended range (10-15%)\n")

                    self.results_text.insert(tk.END, "\n")
            else:
                self.results_text.insert(tk.END, f"TOTAL WEIGHT: {total_weight:.1f} lbs\n\n")

            self.results_text.insert(tk.END, "Item Breakdown:\n")
            for item in items:
                if item.quantity > 1:
                    self.results_text.insert(tk.END, f"  {item.name} (x{item.quantity}): {item.total_weight:.1f} lbs at {item.position_from_transom}ft\n")
                else:
                    self.results_text.insert(tk.END, f"  {item.name}: {item.total_weight:.1f} lbs at {item.position_from_transom}ft\n")

            if battery_banks:
                self.results_text.insert(tk.END, "\nBattery Bank Breakdown:\n")
                for bank in battery_banks:
                    self.results_text.insert(tk.END, f"  {bank.name} ({bank.batteries_per_bank} batteries): {bank.total_weight:.1f} lbs at {bank.position_from_transom}ft\n")

        except ValueError as e:
            messagebox.showerror("Input Error", "Please enter valid numeric values for all fields.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")


def main():
    root = tk.Tk()
    app = BoatCalculatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
