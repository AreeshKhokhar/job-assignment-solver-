import tkinter as tk
from tkinter import filedialog, messagebox
import itertools
import math

class JobAssignmentSolver:
    def __init__(self, root):
        self.root = root
        self.root.title("Job Assignment Solver")
        self.root.geometry("800x700")
        self.root.configure(bg="#e6f2ff")

        self.cost_matrix = []  # Matrix to store costs between jobs and persons
        self.n = 0  # Number of jobs/persons

        # UI Labels and Entry field
        tk.Label(root, text="Job Assignment Solver", font=("Segoe UI", 20, "bold"), bg="#cce7ff",
                 fg="#003366", pady=10).pack(fill="x")
        tk.Label(root, text="Enter number of persons/jobs (n):", font=("Segoe UI", 14), bg="#e6f2ff",
                 fg="#003366").pack(pady=(20, 5))
        self.entry_n = tk.Entry(root, font=("Segoe UI", 14), width=10, justify="center")
        self.entry_n.pack(pady=5)

        tk.Button(root, text="Load Matrix from File", command=self.load_matrix, font=("Segoe UI", 12, "bold"),
                  bg="#339966", fg="white", padx=10, pady=5).pack(pady=15)

        self.output_text = tk.Text(root, height=15, width=80, font=("Courier New", 11), bg="#f9f9f9", fg="#333333")
        self.output_text.pack(padx=10, pady=10, fill='x')
        self.button_frame = tk.Frame(root, bg="#e6f2ff")
        self.button_frame.pack(pady=10, padx=10, fill='x')

    def read_matrix_from_file(self, filename, n):
        # Function to read matrix from file
        with open(filename, 'r') as file:
            lines = file.readlines()
            if len(lines) < n:
                raise ValueError(f"File must have at least {n} rows")
            matrix = []
            for i in range(n):
                row = list(map(int, lines[i].strip().split()[:n]))
                if len(row) != n:
                    raise ValueError(f"Row {i+1} does not have exactly {n} columns")
                matrix.append(row)
            return matrix

    def load_matrix(self):
        self.output_text.delete("1.0", tk.END)
        try:
            self.n = int(self.entry_n.get())
            if self.n <= 0:
                raise ValueError("n must be positive")
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid positive integer for n.")
            return
        filename = filedialog.askopenfilename(title="Select Matrix File", filetypes=[("Text Files", "*.txt")])

        if not filename:
            return
        try:
            self.cost_matrix = self.read_matrix_from_file(filename, self.n)
        except Exception as e:
            messagebox.showerror("File Error", f"Could not read file: {e}")
            return
        self.output_text.insert(tk.END, "Loaded Cost Matrix:\n")
        for row in self.cost_matrix:
            self.output_text.insert(tk.END, "\t".join(f"{val:4}" for val in row) + "\n")
        self.show_algo_buttons()
        self.root.update()

    def show_algo_buttons(self):
        # Reset buttons
        for widget in self.button_frame.winfo_children():
            widget.destroy()
        buttons = [
            ("Brute Force", self.run_brute_force_ui, "#0066cc"),
            ("Branch and Bound", self.run_branch_and_bound_ui, "#cc6600"),
            ("Run Both", self.run_both, "#993399"),
            ("Reset", self.reset_all, "#666666"),
            ("Exit", self.root.quit, "#cc0000")
        ]
        for i, (text, command, bg) in enumerate(buttons):
            tk.Button(self.button_frame, text=text, command=command,
                      font=("Segoe UI", 10, "bold"), fg="white", width=20,
                      bg=bg, relief="raised", borderwidth=2).grid(row=0, column=i,
                                                                  padx=10, pady=5,
                                                                  sticky="ew")
        for i in range(len(buttons)):
            self.button_frame.grid_columnconfigure(i, weight=1)

    def reset_all(self):
        # Reset everything
        self.output_text.delete("1.0", tk.END)
        self.entry_n.delete(0, tk.END)
        self.cost_matrix = []
        self.n = 0
        for widget in self.button_frame.winfo_children():
            widget.destroy()

    def run_brute_force_ui(self):
        if self.n > 10:
            messagebox.showwarning("Input Too Large", 
                                  f"Brute Force cannot handle inputs larger than n=10 due to factorial complexity (n! = {math.factorial(self.n):,}). "
                                  "Please use Branch and Bound instead.")
            self.output_text.insert(tk.END, "\n--- Brute Force Method ---\n")
            self.output_text.insert(tk.END, "Cancelled: Input size too large (n > 10).\n")
            return
        self.run_brute_force(self.cost_matrix, self.n)

    def run_brute_force(self, cost_matrix, n):
        # Brute force tries every possible permutation
        perms = list(itertools.permutations(range(n)))
        min_cost = float('inf')
        best_assignment = []
        for perm in perms:
            current_cost = sum(cost_matrix[i][perm[i]] for i in range(n))  # Total cost of assignment
            if current_cost < min_cost:
                min_cost = current_cost
                best_assignment = [(i + 1, perm[i] + 1) for i in range(n)]
        self.output_text.insert(tk.END, "\n--- Brute Force Method ---\n")
        self.output_text.insert(tk.END, f"Total Cost: {min_cost}\n")
        self.output_text.insert(tk.END, "Assignments:\n")
        for job, person in best_assignment:
            self.output_text.insert(tk.END, f"Job {job} -> Person {person}\n")
        # Instruction count using factorial(n) * n
        self.output_text.insert(tk.END,
                                f"Instruction Count: n! × n = {math.factorial(n)} × "
                                f"{n} = {math.factorial(n) * n}\n")

    def run_branch_and_bound_ui(self):
        self.run_branch_and_bound(self.cost_matrix, self.n)

    def run_branch_and_bound(self, cost_matrix, n):
        best_cost = float('inf')
        best_assign = []
        steps = [0]  # Counts recursive calls

        def explore(assigned, jobs, people, cost, depth):
            nonlocal best_cost, best_assign, steps
            steps[0] += 1  # Count each recursive call
            if depth == n:
                if cost < best_cost:
                    best_cost = cost
                    best_assign = assigned[:]
                return
            bound = cost
            # Calculate bound for remaining assignments
            for i in range(depth, n):
                if i not in jobs:
                    min_cost = float('inf')
                    for j in range(n):
                        if j in people:
                            min_cost = min(min_cost, cost_matrix[i][j])
                    bound += min_cost
            if bound >= best_cost:
                return  # Prune if bound exceeds best cost

            for j in people:
                assigned.append((depth + 1, j + 1))
                new_jobs = jobs | {depth}
                new_people = people - {j}
                new_cost = cost + cost_matrix[depth][j]  # Add cost of current assignment
                explore(assigned, new_jobs, new_people, new_cost, depth + 1)
                assigned.pop()

        explore([], set(), set(range(n)), 0, 0)
        self.output_text.insert(tk.END, "\n--- Branch and Bound Method ---\n")
        self.output_text.insert(tk.END, f"Total Cost: {best_cost}\n")
        self.output_text.insert(tk.END, "Assignments:\n")
        for job, person in best_assign:
            self.output_text.insert(tk.END, f"Job {job} -> Person {person}\n")
        self.output_text.insert(tk.END, f"Instruction Count: {steps[0]}\n")
        return steps[0]

    def run_both(self):
        self.output_text.insert(tk.END, "\n--- Running Both Algorithms ---\n")
        if self.n > 10:
            messagebox.showwarning("Input Too Large for Brute Force", 
                                  f"Brute Force cannot handle inputs larger than n=10 due to factorial complexity (n! = {math.factorial(self.n):,}). "
                                  "Only Branch and Bound will run.")
            self.output_text.insert(tk.END, "\n--- Brute Force Method ---\n")
            self.output_text.insert(tk.END, 
                                   f"Skipped: Brute Force cannot handle inputs larger than n=10 due to factorial complexity (n! = {math.factorial(self.n):,}).\n")
            bb_steps = self.run_branch_and_bound(self.cost_matrix, self.n)
            self.compare(self.n, bb_steps, brute_force_skipped=True)
        else:
            self.run_brute_force(self.cost_matrix, self.n)
            bb_steps = self.run_branch_and_bound(self.cost_matrix, self.n)
            self.compare(self.n, bb_steps, brute_force_skipped=False)

    def compare(self, n, bb_steps, brute_force_skipped=False):
        self.output_text.insert(tk.END, "\n--- Comparison ---\n")
        if brute_force_skipped:
            self.output_text.insert(tk.END,
                                   f"Brute Force Instructions: Skipped (n > 10, n! = {math.factorial(n):,})\n")
        else:
            brute_force_instructions = math.factorial(n) * n  # Theoretical instruction count for brute force
            self.output_text.insert(tk.END,
                                   f"Brute Force Instructions: {brute_force_instructions}\n")
        branch_bound_instructions = bb_steps  # Actual recursive calls from BnB
        self.output_text.insert(tk.END,
                                f"Branch and Bound Instructions: {branch_bound_instructions}\n")
        self.output_text.insert(tk.END, "\n")
        if brute_force_skipped:
            self.output_text.insert(tk.END, "Comparison not possible: Brute Force was skipped due to large input.\n")
        else:
            if brute_force_instructions > branch_bound_instructions:
                self.output_text.insert(tk.END, "Branch and Bound is better by instruction count.\n")
            elif brute_force_instructions < branch_bound_instructions:
                self.output_text.insert(tk.END, "Brute Force is better by instruction count.\n")
            else:
                self.output_text.insert(tk.END, "Same instruction count.\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = JobAssignmentSolver(root)
    root.mainloop()