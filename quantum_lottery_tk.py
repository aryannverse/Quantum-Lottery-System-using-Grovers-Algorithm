import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from qiskit.visualization import plot_histogram

from quantum_lottery import run_quantum_lottery_experiment


class QuantumLotteryApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Quantum Lottery System (Grover)")
        self.root.geometry("980x720")
        self.root.minsize(860, 620)

        self.qubits_var = tk.StringVar(value="2")
        self.shots_var = tk.StringVar(value="2048")

        self.winner_var = tk.StringVar(value="-")
        self.iterations_var = tk.StringVar(value="-")
        self.top_result_var = tk.StringVar(value="-")
        self.match_var = tk.StringVar(value="-")
        self.space_size_var = tk.StringVar(value="-")
        self.status_var = tk.StringVar(value="Ready")

        self.current_fig = None
        self.canvas = None

        self._build_ui()

    def _build_ui(self) -> None:
        outer = ttk.Frame(self.root, padding=12)
        outer.pack(fill=tk.BOTH, expand=True)

        controls = ttk.LabelFrame(outer, text="Run Configuration", padding=10)
        controls.pack(fill=tk.X)

        ttk.Label(controls, text="Qubits:").grid(row=0, column=0, sticky=tk.W, padx=(0, 8), pady=4)
        qubits_entry = ttk.Entry(controls, textvariable=self.qubits_var, width=12)
        qubits_entry.grid(row=0, column=1, sticky=tk.W, pady=4)

        ttk.Label(controls, text="Shots:").grid(row=0, column=2, sticky=tk.W, padx=(20, 8), pady=4)
        shots_entry = ttk.Entry(controls, textvariable=self.shots_var, width=12)
        shots_entry.grid(row=0, column=3, sticky=tk.W, pady=4)

        self.run_button = ttk.Button(controls, text="Run Quantum Lottery", command=self.run_lottery)
        self.run_button.grid(row=0, column=4, padx=(20, 10), pady=4)

        self.save_button = ttk.Button(
            controls,
            text="Save Histogram",
            command=self.save_histogram,
            state=tk.DISABLED,
        )
        self.save_button.grid(row=0, column=5, padx=(0, 10), pady=4)

        ttk.Label(controls, textvariable=self.status_var).grid(
            row=0,
            column=6,
            sticky=tk.W,
            padx=(8, 0),
            pady=4,
        )

        results = ttk.LabelFrame(outer, text="Latest Result", padding=10)
        results.pack(fill=tk.X, pady=(10, 10))

        result_rows = [
            ("Search Space Size", self.space_size_var),
            ("Winning Number", self.winner_var),
            ("Grover Iterations", self.iterations_var),
            ("Top Measured Result", self.top_result_var),
            ("Match", self.match_var),
        ]

        for idx, (label, variable) in enumerate(result_rows):
            ttk.Label(results, text=f"{label}:").grid(row=idx, column=0, sticky=tk.W, padx=(0, 12), pady=2)
            ttk.Label(results, textvariable=variable).grid(row=idx, column=1, sticky=tk.W, pady=2)

        plot_box = ttk.LabelFrame(outer, text="Measurement Histogram", padding=6)
        plot_box.pack(fill=tk.BOTH, expand=True)

        self.plot_frame = ttk.Frame(plot_box)
        self.plot_frame.pack(fill=tk.BOTH, expand=True)

    @staticmethod
    def _parse_positive_int(value: str, field_name: str) -> int:
        try:
            parsed = int(value)
        except ValueError as exc:
            raise ValueError(f"{field_name} must be an integer.") from exc

        if parsed < 1:
            raise ValueError(f"{field_name} must be >= 1.")
        return parsed

    def run_lottery(self) -> None:
        try:
            num_qubits = self._parse_positive_int(self.qubits_var.get().strip(), "Qubits")
            shots = self._parse_positive_int(self.shots_var.get().strip(), "Shots")
        except ValueError as err:
            messagebox.showerror("Invalid input", str(err))
            return

        self.status_var.set("Running...")
        self.run_button.config(state=tk.DISABLED)
        self.root.update_idletasks()

        try:
            result = run_quantum_lottery_experiment(num_qubits, shots)
            fig = plot_histogram(
                result["counts"],
                title="Quantum Lottery Result Distribution (Grover Search)",
            )
            self._render_figure(fig)

            self.space_size_var.set(str(2**num_qubits))
            self.winner_var.set(result["winner"])
            self.iterations_var.set(str(result["iterations"]))
            self.top_result_var.set(result["top_result"])
            self.match_var.set("Yes" if result["match"] else "No")

            self.status_var.set("Completed")
            self.save_button.config(state=tk.NORMAL)
        except Exception as err:  # broad catch so GUI reports runtime issues cleanly
            self.status_var.set("Failed")
            messagebox.showerror("Execution error", str(err))
        finally:
            self.run_button.config(state=tk.NORMAL)

    def _render_figure(self, fig) -> None:
        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None

        if self.current_fig is not None:
            plt.close(self.current_fig)

        self.current_fig = fig
        self.canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def save_histogram(self) -> None:
        if self.current_fig is None:
            messagebox.showinfo("No histogram", "Run the simulation first to create a histogram.")
            return

        path = filedialog.asksaveasfilename(
            title="Save Histogram",
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")],
            initialfile="grover_lottery_histogram.png",
        )

        if not path:
            return

        self.current_fig.savefig(path, dpi=200, bbox_inches="tight")
        self.status_var.set(f"Saved: {path}")


def main() -> None:
    root = tk.Tk()
    app = QuantumLotteryApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
