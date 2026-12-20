"""
interface.py - Interfaz gráfica principal (CustomTkinter).

Responsable: Samuel Mundaray (KAN-16: Formulario GUI de entrada y configuración)
Integración backend <-> GUI: Luis Mora (KAN-19)
"""

from __future__ import annotations

from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from core.metrics import SimulationMetrics, calculate_metrics
from core.process import Process
from core.scheduler import Scheduler
from ui.gantt_chart import build_gantt_figure, format_gantt_text
from ui.results_display import (
    build_comparison_figure,
    format_comparison_table,
    format_metrics_table,
)
from utils.file_handler import load_processes, save_processes
from utils.process_generator import generate_random_processes

ALGORITMOS = ("FCFS", "SJF", "Round Robin", "Prioridad", "SRTF")


class SimulatorApp(ctk.CTk):
    """Ventana principal del simulador de planificación de CPU."""

    def __init__(self) -> None:
        """Inicializa la ventana, el estado y los paneles de la interfaz."""
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Simulador de Planificación de CPU - UCAB SO")
        self.geometry("1260x780")
        self.minsize(1040, 660)

        self.processes: list[Process] = []
        self.scheduler = Scheduler()
        self.dark_mode = True
        self._gantt_canvas: FigureCanvasTkAgg | None = None
        self._comp_canvas: FigureCanvasTkAgg | None = None
        self._last_metrics_by_algo: dict[str, SimulationMetrics] | None = None

        self._build_layout()
        self._load_default_mock()

    def _build_layout(self) -> None:
        """Construye la estructura principal: panel izquierdo y pestañas."""
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._left_panel = ctk.CTkScrollableFrame(self, width=420, corner_radius=8)
        self._left_panel.grid(row=0, column=0, sticky="nsew", padx=(12, 6), pady=12)

        self._right_panel = ctk.CTkFrame(self, corner_radius=8)
        self._right_panel.grid(row=0, column=1, sticky="nsew", padx=(6, 12), pady=12)
        self._right_panel.grid_rowconfigure(0, weight=1)
        self._right_panel.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_process_form()
        self._build_process_table()
        self._build_algorithm_config()
        self._build_actions()
        self._build_results_tabs()

    def _build_header(self) -> None:
        """Título y selector de tema claro/oscuro."""
        header = ctk.CTkFrame(self._left_panel, fg_color="transparent")
        header.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            header,
            text="Configuración",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).pack(side="left")

        self._theme_switch = ctk.CTkSwitch(
            header,
            text="Oscuro",
            command=self._toggle_theme,
        )
        self._theme_switch.select()
        self._theme_switch.pack(side="right")

    def _build_process_form(self) -> None:
        """Formulario para agregar o editar un proceso manualmente."""
        card = ctk.CTkFrame(self._left_panel)
        card.pack(fill="x", pady=6)
        card.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkLabel(
            card,
            text="Gestión de Procesos",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, columnspan=4, sticky="w", padx=10, pady=(8, 4))

        labels = ("PID", "Llegada", "Ráfaga", "Prioridad")
        for col, text in enumerate(labels):
            ctk.CTkLabel(card, text=text, font=ctk.CTkFont(size=11)).grid(
                row=1, column=col, sticky="w", padx=6
            )

        self._pid_entry = ctk.CTkEntry(card, width=60, placeholder_text="P1")
        self._pid_entry.grid(row=2, column=0, padx=6, pady=(0, 8), sticky="ew")

        self._arrival_entry = ctk.CTkEntry(card, width=60, placeholder_text="0")
        self._arrival_entry.grid(row=2, column=1, padx=6, pady=(0, 8), sticky="ew")

        self._burst_entry = ctk.CTkEntry(card, width=60, placeholder_text="4")
        self._burst_entry.grid(row=2, column=2, padx=6, pady=(0, 8), sticky="ew")

        self._priority_entry = ctk.CTkEntry(card, width=60, placeholder_text="0")
        self._priority_entry.grid(row=2, column=3, padx=6, pady=(0, 8), sticky="ew")

        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.grid(row=3, column=0, columnspan=4, sticky="ew", padx=6, pady=(0, 8))
        btns.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkButton(
            btns, text="Agregar", command=self._add_process, height=28, width=80
        ).grid(row=0, column=0, padx=3, sticky="ew")
        ctk.CTkButton(
            btns, text="Actualizar", command=self._update_process, height=28, width=80
        ).grid(row=0, column=1, padx=3, sticky="ew")
        ctk.CTkButton(
            btns,
            text="Eliminar",
            fg_color="#B91C1C",
            hover_color="#991B1B",
            command=self._delete_process,
            height=28,
            width=80,
        ).grid(row=0, column=2, padx=3, sticky="ew")

    def _build_process_table(self) -> None:
        """Tabla Treeview con los procesos cargados y botones de E/S."""
        card = ctk.CTkFrame(self._left_panel)
        card.pack(fill="x", pady=6)

        columns = ("pid", "arrival", "burst", "priority")
        self._tree = ttk.Treeview(
            card, columns=columns, show="headings", height=7, selectmode="browse"
        )
        self._tree.heading("pid", text="PID")
        self._tree.heading("arrival", text="Llegada")
        self._tree.heading("burst", text="Ráfaga")
        self._tree.heading("priority", text="Prioridad")

        for col, width in (("pid", 70), ("arrival", 75), ("burst", 75), ("priority", 75)):
            self._tree.column(col, width=width, anchor="center")

        self._tree.pack(fill="x", padx=8, pady=(8, 4))
        self._tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        io_row = ctk.CTkFrame(card, fg_color="transparent")
        io_row.pack(fill="x", padx=6, pady=(0, 8))
        io_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkButton(
            io_row, text="Cargar", command=self._load_file, height=26
        ).grid(row=0, column=0, padx=2, sticky="ew")
        ctk.CTkButton(
            io_row, text="Guardar", command=self._save_file, height=26
        ).grid(row=0, column=1, padx=2, sticky="ew")
        ctk.CTkButton(
            io_row, text="Aleatorios", command=self._generate_random, height=26
        ).grid(row=0, column=2, padx=2, sticky="ew")
        ctk.CTkButton(
            io_row,
            text="Limpiar",
            fg_color="#475569",
            hover_color="#334155",
            command=self._clear_processes,
            height=26,
        ).grid(row=0, column=3, padx=2, sticky="ew")

    def _build_algorithm_config(self) -> None:
        """Selector de algoritmo y parámetros (quantum / prioridad)."""
        card = ctk.CTkFrame(self._left_panel)
        card.pack(fill="x", pady=6)

        ctk.CTkLabel(
            card,
            text="Algoritmo de Planificación",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(anchor="w", padx=10, pady=(8, 4))

        self._algo_var = ctk.StringVar(value="FCFS")
        self._algo_menu = ctk.CTkOptionMenu(
            card,
            values=list(ALGORITMOS),
            variable=self._algo_var,
            command=self._on_algorithm_change,
        )
        self._algo_menu.pack(fill="x", padx=10, pady=(0, 8))

        params = ctk.CTkFrame(card, fg_color="transparent")
        params.pack(fill="x", padx=10, pady=(0, 8))

        ctk.CTkLabel(params, text="Quantum (RR):").pack(side="left")
        self._quantum_entry = ctk.CTkEntry(params, width=64)
        self._quantum_entry.insert(0, "2")
        self._quantum_entry.pack(side="left", padx=(6, 14))

        self._preemptive_var = ctk.BooleanVar(value=False)
        self._preemptive_check = ctk.CTkCheckBox(
            params,
            text="Apropiativa",
            variable=self._preemptive_var,
        )
        self._preemptive_check.pack(side="left")

        self._on_algorithm_change(self._algo_var.get())

    def _build_actions(self) -> None:
        """Botones principales de ejecución y etiqueta de estado."""
        ctk.CTkButton(
            self._left_panel,
            text="Ejecutar Simulación",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36,
            command=self._run_simulation,
        ).pack(fill="x", pady=(8, 4))

        ctk.CTkButton(
            self._left_panel,
            text="Comparar Todos los Algoritmos",
            fg_color="#0F766E",
            hover_color="#115E59",
            height=34,
            command=self._run_comparison,
        ).pack(fill="x", pady=(2, 6))

        self._status_label = ctk.CTkLabel(
            self._left_panel,
            text="Listo. Agrega procesos o carga un archivo CSV/JSON.",
            wraplength=380,
            justify="left",
            font=ctk.CTkFont(size=11),
            text_color="#94A3B8",
        )
        self._status_label.pack(fill="x", pady=(2, 4))

    def _build_results_tabs(self) -> None:
        """Pestañas derechas para Gantt, métricas y comparativa."""
        self._tabs = ctk.CTkTabview(self._right_panel)
        self._tabs.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        tab_gantt = self._tabs.add("Diagrama de Gantt")
        tab_metrics = self._tabs.add("Métricas")
        tab_comp = self._tabs.add("Comparativa")

        # Pestaña 1: Gantt
        tab_gantt.grid_rowconfigure(0, weight=3)
        tab_gantt.grid_rowconfigure(1, weight=1)
        tab_gantt.grid_columnconfigure(0, weight=1)

        self._gantt_frame = ctk.CTkFrame(tab_gantt)
        self._gantt_frame.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        self._gantt_placeholder = ctk.CTkLabel(
            self._gantt_frame,
            text="Ejecuta una simulación para visualizar el diagrama de Gantt.",
        )
        self._gantt_placeholder.pack(expand=True)

        self._gantt_textbox = ctk.CTkTextbox(
            tab_gantt, font=ctk.CTkFont(family="Consolas", size=12), height=120
        )
        self._gantt_textbox.grid(row=1, column=0, sticky="nsew", padx=6, pady=(0, 6))

        # Pestaña 2: Tabla de métricas
        tab_metrics.grid_rowconfigure(0, weight=1)
        tab_metrics.grid_columnconfigure(0, weight=1)

        self._metrics_textbox = ctk.CTkTextbox(
            tab_metrics, font=ctk.CTkFont(family="Consolas", size=13)
        )
        self._metrics_textbox.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)

        # Pestaña 3: Comparativa multialgoritmo
        tab_comp.grid_rowconfigure(0, weight=3)
        tab_comp.grid_rowconfigure(1, weight=1)
        tab_comp.grid_columnconfigure(0, weight=1)

        self._comp_frame = ctk.CTkFrame(tab_comp)
        self._comp_frame.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        self._comp_placeholder = ctk.CTkLabel(
            self._comp_frame,
            text="Pulsa 'Comparar Todos los Algoritmos' para ver el gráfico.",
        )
        self._comp_placeholder.pack(expand=True)

        self._comp_textbox = ctk.CTkTextbox(
            tab_comp, font=ctk.CTkFont(family="Consolas", size=12), height=140
        )
        self._comp_textbox.grid(row=1, column=0, sticky="nsew", padx=6, pady=(0, 6))

    def _load_default_mock(self) -> None:
        """Carga el Conjunto 1 como datos iniciales de demostración."""
        mock = [
            Process("P1", 0, 8, 3),
            Process("P2", 1, 4, 1),
            Process("P3", 2, 9, 4),
            Process("P4", 3, 5, 2),
        ]
        self.processes = mock
        self._refresh_tree()
        self._set_status("Conjunto de prueba cargado (4 procesos).")

    def _toggle_theme(self) -> None:
        """Alterna entre tema oscuro y claro y redibuja el gráfico comparativo."""
        self.dark_mode = bool(self._theme_switch.get())
        ctk.set_appearance_mode("dark" if self.dark_mode else "light")
        self._theme_switch.configure(text="Oscuro" if self.dark_mode else "Claro")
        if self._last_metrics_by_algo:
            fig = build_comparison_figure(
                self._last_metrics_by_algo, dark_mode=self.dark_mode
            )
            self._render_comparison_figure(fig)

    def _on_algorithm_change(self, algo: str) -> None:
        """Habilita o deshabilita quantum y apropiativa según el algoritmo."""
        is_rr = algo == "Round Robin"
        is_prio = algo == "Prioridad"
        self._quantum_entry.configure(state="normal" if is_rr else "disabled")
        self._preemptive_check.configure(state="normal" if is_prio else "disabled")

    def _parse_process_form(self) -> Process:
        """Valida los campos del formulario y devuelve una instancia de Process."""
        pid = self._pid_entry.get().strip()
        if not pid:
            raise ValueError("El PID no puede estar vacío.")
        try:
            arrival = int(self._arrival_entry.get().strip())
            burst = int(self._burst_entry.get().strip())
            prio = int(self._priority_entry.get().strip() or "0")
        except ValueError as exc:
            raise ValueError(
                "Llegada, Ráfaga y Prioridad deben ser números enteros."
            ) from exc

        if arrival < 0:
            raise ValueError("El tiempo de llegada debe ser >= 0.")
        if burst <= 0:
            raise ValueError("La ráfaga de CPU debe ser > 0.")
        if prio < 0:
            raise ValueError("La prioridad debe ser >= 0.")

        return Process(
            pid=pid,
            arrival_time=arrival,
            burst_time=burst,
            priority=prio,
        )

    def _parse_quantum(self) -> int:
        """Valida y devuelve el quantum configurado."""
        raw = self._quantum_entry.get().strip() or "2"
        try:
            quantum = int(raw)
        except ValueError as exc:
            raise ValueError("El quantum debe ser un entero positivo.") from exc
        if quantum <= 0:
            raise ValueError("El quantum debe ser mayor que 0.")
        return quantum

    def _refresh_tree(self) -> None:
        """Actualiza la tabla Treeview con la lista actual de procesos."""
        for item in self._tree.get_children():
            self._tree.delete(item)
        for proc in self.processes:
            self._tree.insert(
                "",
                "end",
                iid=proc.pid,
                values=(proc.pid, proc.arrival_time, proc.burst_time, proc.priority),
            )

    def _on_tree_select(self, _event: object) -> None:
        """Carga el proceso seleccionado en los campos del formulario."""
        sel = self._tree.selection()
        if not sel:
            return
        pid = sel[0]
        proc = next((p for p in self.processes if p.pid == pid), None)
        if proc is None:
            return
        for entry, value in (
            (self._pid_entry, proc.pid),
            (self._arrival_entry, str(proc.arrival_time)),
            (self._burst_entry, str(proc.burst_time)),
            (self._priority_entry, str(proc.priority)),
        ):
            entry.delete(0, "end")
            entry.insert(0, value)

    def _add_process(self) -> None:
        """Agrega un nuevo proceso si el PID no existe."""
        try:
            proc = self._parse_process_form()
        except ValueError as exc:
            messagebox.showwarning("Dato inválido", str(exc))
            return

        if any(p.pid == proc.pid for p in self.processes):
            messagebox.showwarning(
                "PID duplicado", f"Ya existe un proceso con PID '{proc.pid}'."
            )
            return

        self.processes.append(proc)
        self._refresh_tree()
        self._set_status(f"Proceso {proc.pid} agregado ({len(self.processes)} en total).")

    def _update_process(self) -> None:
        """Actualiza el proceso seleccionado en la tabla."""
        sel = self._tree.selection()
        if not sel:
            messagebox.showinfo("Selección", "Selecciona un proceso de la tabla.")
            return
        old_pid = sel[0]
        try:
            updated = self._parse_process_form()
        except ValueError as exc:
            messagebox.showwarning("Dato inválido", str(exc))
            return

        if updated.pid != old_pid and any(p.pid == updated.pid for p in self.processes):
            messagebox.showwarning(
                "PID duplicado", f"Ya existe un proceso con PID '{updated.pid}'."
            )
            return

        idx = next(i for i, p in enumerate(self.processes) if p.pid == old_pid)
        self.processes[idx] = updated
        self._refresh_tree()
        self._set_status(f"Proceso {updated.pid} actualizado.")

    def _delete_process(self) -> None:
        """Elimina el proceso seleccionado en la tabla."""
        sel = self._tree.selection()
        if not sel:
            messagebox.showinfo("Selección", "Selecciona un proceso para eliminar.")
            return
        pid = sel[0]
        self.processes = [p for p in self.processes if p.pid != pid]
        self._refresh_tree()
        self._set_status(f"Proceso {pid} eliminado.")

    def _clear_processes(self) -> None:
        """Vacía la lista de procesos cargados."""
        self.processes.clear()
        self._refresh_tree()
        self._set_status("Lista de procesos limpiada.")

    def _load_file(self) -> None:
        """Abre un diálogo para cargar procesos desde CSV o JSON."""
        path = filedialog.askopenfilename(
            title="Cargar procesos",
            filetypes=[("CSV / JSON", "*.csv *.json"), ("Todos", "*.*")],
        )
        if not path:
            return
        try:
            loaded = load_processes(path)
        except (OSError, TypeError, ValueError) as exc:
            messagebox.showerror("Error al cargar", str(exc))
            return
        self.processes = loaded
        self._refresh_tree()
        self._set_status(f"Cargados {len(loaded)} procesos desde archivo.")

    def _save_file(self) -> None:
        """Abre un diálogo para guardar los procesos actuales en CSV o JSON."""
        if not self.processes:
            messagebox.showinfo("Sin datos", "No hay procesos para guardar.")
            return
        path = filedialog.asksaveasfilename(
            title="Guardar procesos",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv"), ("JSON", "*.json")],
        )
        if not path:
            return
        try:
            save_processes(self.processes, path)
        except (OSError, TypeError, ValueError) as exc:
            messagebox.showerror("Error al guardar", str(exc))
            return
        self._set_status("Procesos guardados correctamente.")

    def _generate_random(self) -> None:
        """Genera 6 procesos aleatorios de prueba."""
        self.processes = generate_random_processes(count=6, max_arrival=10, max_burst=12)
        self._refresh_tree()
        self._set_status("Generados 6 procesos aleatorios.")

    def _set_textbox(self, box: ctk.CTkTextbox, text: str) -> None:
        """Reemplaza el contenido de un CTkTextbox."""
        box.delete("1.0", "end")
        box.insert("1.0", text)

    def _render_gantt_figure(self, fig: Figure) -> None:
        """Incrusta una figura Matplotlib en la pestaña de Gantt."""
        if self._gantt_placeholder.winfo_exists():
            self._gantt_placeholder.destroy()
        if self._gantt_canvas is not None:
            self._gantt_canvas.get_tk_widget().destroy()
        self._gantt_canvas = FigureCanvasTkAgg(fig, master=self._gantt_frame)
        self._gantt_canvas.draw()
        self._gantt_canvas.get_tk_widget().pack(fill="both", expand=True)

    def _render_comparison_figure(self, fig: Figure) -> None:
        """Incrusta una figura Matplotlib en la pestaña de Comparativa."""
        if self._comp_placeholder.winfo_exists():
            self._comp_placeholder.destroy()
        if self._comp_canvas is not None:
            self._comp_canvas.get_tk_widget().destroy()
        self._comp_canvas = FigureCanvasTkAgg(fig, master=self._comp_frame)
        self._comp_canvas.draw()
        self._comp_canvas.get_tk_widget().pack(fill="both", expand=True)

    def _run_simulation(self) -> None:
        """Ejecuta el algoritmo seleccionado y muestra Gantt y métricas."""
        if not self.processes:
            messagebox.showwarning("Sin procesos", "Agrega al menos un proceso.")
            return

        algo = self._algo_var.get()
        try:
            quantum = self._parse_quantum()
            result = self.scheduler.run(
                self.processes,
                algo,
                quantum=quantum,
                preemptive=self._preemptive_var.get(),
            )
            metrics = calculate_metrics(result)
        except NotImplementedError:
            messagebox.showinfo(
                "Módulo pendiente",
                f"El algoritmo '{algo}' aún no está implementado en el backend.",
            )
            self._set_status(f"Pendiente: implementación de {algo} en backend.")
            return
        except (TypeError, ValueError) as exc:
            messagebox.showerror("Error de simulación", str(exc))
            return

        self._set_textbox(self._metrics_textbox, format_metrics_table(metrics))

        try:
            gantt_text = format_gantt_text(result.gantt)
        except NotImplementedError:
            gantt_text = "  ".join(
                f"{seg.pid or 'IDLE'}[{seg.start}-{seg.end}]" for seg in result.gantt
            )
        self._set_textbox(self._gantt_textbox, f"Secuencia Gantt:\n{gantt_text}")

        try:
            fig = build_gantt_figure(
                result.gantt, title=f"Diagrama de Gantt - {result.algorithm}"
            )
            self._render_gantt_figure(fig)
        except NotImplementedError:
            self._set_status(
                f"{result.algorithm} ejecutado. Gráfico Gantt pendiente (KAN-17)."
            )
        else:
            self._set_status(f"Simulación completada: {result.algorithm}.")

        self._tabs.set("Diagrama de Gantt")

    def _run_comparison(self) -> None:
        """Ejecuta todos los algoritmos y muestra la comparativa visual y tabular."""
        if not self.processes:
            messagebox.showwarning("Sin procesos", "Agrega al menos un proceso.")
            return

        try:
            quantum = self._parse_quantum()
            results = self.scheduler.compare_all(self.processes, quantum=quantum)
            metrics_by_algo = {
                name: calculate_metrics(res) for name, res in results.items()
            }
        except NotImplementedError:
            messagebox.showinfo(
                "Módulo pendiente",
                "Faltan algoritmos por implementar en el backend (KAN-10 a KAN-14).",
            )
            self._set_status("Pendiente: algoritmos del backend para comparar.")
            return
        except (TypeError, ValueError) as exc:
            messagebox.showerror("Error en comparativa", str(exc))
            return

        self._last_metrics_by_algo = metrics_by_algo
        fig = build_comparison_figure(metrics_by_algo, dark_mode=self.dark_mode)
        self._render_comparison_figure(fig)
        self._set_textbox(
            self._comp_textbox, format_comparison_table(metrics_by_algo)
        )
        self._tabs.set("Comparativa")
        self._set_status("Comparativa multialgoritmo completada.")

    def _set_status(self, message: str) -> None:
        """Actualiza la barra de estado inferior del panel izquierdo."""
        self._status_label.configure(text=message)

    def run(self) -> None:
        """Inicia el bucle principal de eventos de la GUI."""
        self.mainloop()