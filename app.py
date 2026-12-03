import os
import shutil
import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


class ActDesktop:
    def __init__(self, root):
        self.root = root
        root.title("Local Actions — GitHub Actions Runner")
        root.geometry("1000x760")
        root.minsize(800, 620)

        self.project = tk.StringVar()
        self.workflow = tk.StringVar()
        self.job = tk.StringVar()
        self.event = tk.StringVar(value="push")
        self.platform = tk.StringVar(value="ubuntu-latest=catthehacker/ubuntu:act-latest")
        self.status = tk.StringVar(value="Choose a repository folder and workflow file.")
        self._build()

    def _build(self):
        outer = ttk.Frame(self.root, padding=16)
        outer.pack(fill="both", expand=True)

        ttk.Label(outer, text="Local Actions", font=("TkDefaultFont", 22, "bold")).pack(anchor="w")
        ttk.Label(
            outer,
            text="Run GitHub Actions workflows locally with nektos/act and Docker/Podman.",
            wraplength=900
        ).pack(anchor="w", pady=(3, 14))

        files = ttk.LabelFrame(outer, text="Workflow", padding=12)
        files.pack(fill="x", pady=(0, 12))
        self._row(files, "Repository folder", self.project, self.pick_project)
        self._row(files, "Workflow YAML", self.workflow, self.pick_workflow)

        opts = ttk.LabelFrame(outer, text="Run options", padding=12)
        opts.pack(fill="x", pady=(0, 12))
        row = ttk.Frame(opts)
        row.pack(fill="x", pady=4)
        ttk.Label(row, text="Event", width=20).pack(side="left")
        ttk.Combobox(row, textvariable=self.event, values=[
            "push", "pull_request", "workflow_dispatch", "schedule", "release"
        ], state="readonly", width=24).pack(side="left")
        ttk.Label(row, text="Job ID (optional)", padding=(18, 0, 0, 0)).pack(side="left")
        ttk.Entry(row, textvariable=self.job, width=24).pack(side="left", padx=8)

        row2 = ttk.Frame(opts)
        row2.pack(fill="x", pady=4)
        ttk.Label(row2, text="Runner image mapping", width=20).pack(side="left")
        ttk.Entry(row2, textvariable=self.platform).pack(side="left", fill="x", expand=True)
        ttk.Label(
            opts,
            text="Default image is act's Ubuntu runner. First run may download a large container image.",
            foreground="#666"
        ).pack(anchor="w", pady=(4, 0))

        buttons = ttk.Frame(outer)
        buttons.pack(fill="x", pady=(0, 10))
        self.run_button = ttk.Button(buttons, text="▶ Run workflow locally", command=self.run)
        self.run_button.pack(side="left")
        ttk.Button(buttons, text="Dry run (list planned steps)", command=self.dry_run).pack(side="left", padx=8)
        ttk.Button(buttons, text="Check dependencies", command=self.check).pack(side="left")
        ttk.Label(buttons, textvariable=self.status).pack(side="right")

        logbox = ttk.LabelFrame(outer, text="Runner logs", padding=8)
        logbox.pack(fill="both", expand=True)
        self.log = tk.Text(logbox, wrap="word", font=("TkFixedFont", 10), state="disabled")
        scroll = ttk.Scrollbar(logbox, command=self.log.yview)
        self.log.configure(yscrollcommand=scroll.set)
        self.log.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        ttk.Label(
            outer,
            text="Requires act plus Docker Engine or a Docker-compatible Podman socket. Workflows run with your local user permissions; only run trusted repositories.",
            foreground="#9b3b25", wraplength=920
        ).pack(anchor="w", pady=(10, 0))

    def _row(self, parent, label, variable, callback):
        r = ttk.Frame(parent)
        r.pack(fill="x", pady=4)
        ttk.Label(r, text=label, width=20).pack(side="left")
        ttk.Entry(r, textvariable=variable).pack(side="left", fill="x", expand=True, padx=8)
        ttk.Button(r, text="Browse…", command=callback).pack(side="left")

    def pick_project(self):
        p = filedialog.askdirectory(title="Choose repository root")
        if p:
            self.project.set(p)
            default = Path(p) / ".github" / "workflows"
            if default.is_dir():
                candidates = sorted(list(default.glob("*.yml")) + list(default.glob("*.yaml")))
                if candidates and not self.workflow.get():
                    self.workflow.set(str(candidates[0]))

    def pick_workflow(self):
        p = filedialog.askopenfilename(
            filetypes=[("GitHub workflow YAML", "*.yml *.yaml"), ("All files", "*.*")]
        )
        if p:
            self.workflow.set(p)
            if not self.project.get():
                self.project.set(str(Path(p).resolve().parent.parent.parent))

    def log_line(self, text):
        def append():
            self.log.configure(state="normal")
            self.log.insert("end", text)
            self.log.see("end")
            self.log.configure(state="disabled")
        self.root.after(0, append)

    def _validate(self):
        project = Path(self.project.get()).expanduser().resolve()
        workflow = Path(self.workflow.get()).expanduser().resolve()
        if not project.is_dir():
            raise ValueError("Choose a valid repository folder.")
        if not workflow.is_file() or workflow.suffix.lower() not in (".yml", ".yaml"):
            raise ValueError("Choose a valid .yml or .yaml workflow.")
        try:
            rel = workflow.relative_to(project)
        except ValueError:
            raise ValueError("The workflow file must be inside the selected repository folder.")
        if not shutil.which("act"):
            raise ValueError("Could not find 'act'. Install nektos/act and make sure it is on PATH.")
        if not (shutil.which("docker") or shutil.which("podman")):
            raise ValueError("Docker or Podman is required. Install and start a container engine.")
        return project, rel

    def check(self):
        lines = []
        for tool in ("act", "docker", "podman"):
            path = shutil.which(tool)
            lines.append(f"{tool}: {path or 'not found'}")
        messagebox.showinfo("Dependencies", "\n".join(lines) + "\n\nDocker-compatible engine must be running.")

    def _command(self, dry=False):
        project, rel = self._validate()
        cmd = ["act", self.event.get(), "-W", str(rel)]
        mapping = self.platform.get().strip()
        if mapping:
            cmd += ["-P", mapping]
        if self.job.get().strip():
            cmd += ["-j", self.job.get().strip()]
        artifact_dir = project / ".local-actions" / "artifacts"
        artifact_dir.mkdir(parents=True, exist_ok=True)
        cmd += ["--artifact-server-path", str(artifact_dir)]
        if dry:
            cmd.append("-n")
        return cmd, project

    def _start(self, dry=False):
        try:
            cmd, cwd = self._command(dry)
        except Exception as e:
            messagebox.showerror("Cannot start workflow", str(e))
            return
        self.run_button.configure(state="disabled")
        self.status.set("Dry run…" if dry else "Running…")
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")
        self.log_line("$ " + " ".join(cmd) + "\n\n")
        threading.Thread(target=self._worker, args=(cmd, cwd), daemon=True).start()

    def run(self):
        if not messagebox.askyesno(
            "Run local workflow?",
            "This runs workflow steps and third-party actions in containers on your computer.\n"
            "Only run workflows from repositories you trust.\n\nContinue?"
        ):
            return
        self._start(False)

    def dry_run(self):
        self._start(True)

    def _worker(self, cmd, cwd):
        try:
            env = os.environ.copy()
            # act uses the Docker API. Podman users can expose its compatibility socket.
            proc = subprocess.Popen(
                cmd, cwd=cwd, env=env, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, bufsize=1
            )
            for line in proc.stdout:
                self.log_line(line)
            code = proc.wait()
            status = "Completed" if code == 0 else f"Failed (exit {code})"
            self.log_line(f"\nProcess exited with code {code}.\n")
        except Exception as e:
            status = "Failed"
            self.log_line(f"\nRunner error: {e}\n")

        def finish():
            self.run_button.configure(state="normal")
            self.status.set(status)
        self.root.after(0, finish)


if __name__ == "__main__":
    root = tk.Tk()
    ActDesktop(root)
    root.mainloop()
