# Local Actions Runner

A desktop application for running GitHub Actions workflows locally on Linux using
[`nektos/act`](https://github.com/nektos/act).

The app provides a graphical interface for selecting a repository, choosing a
workflow and event, and viewing the run output. It is intended to make local
workflow testing easier before pushing changes to GitHub.

> **Compatibility note:** `act` implements a large subset of GitHub Actions, but
> it is not a complete replacement for GitHub-hosted runners. Workflows that rely
> on GitHub-specific services, permissions, secrets, hosted-runner behavior, or
> other unavailable services may need adjustments.

## Features

- Select a local repository.
- Select a workflow YAML file.
- Choose the event to simulate.
- Optionally run a specific job.
- Configure the runner image mapping.
- Perform a dry run.
- View command output and execution logs in the app.
- Use the bundled `act` executable in packaged builds.

## Requirements

- Linux (the initial packaged build targets x86_64).
- Python 3.10 or newer when running from source.
- Tkinter for the desktop interface.
- Docker, or a Docker-compatible Podman service/socket.
- Internet access the first time runner images or workflow action dependencies
  need to be downloaded.

The AppImage bundles the application and `act`; it does **not** bundle Docker,
Podman, container images, or every dependency required by individual workflows.

## Fedora setup

Install Podman:

```bash
sudo dnf install podman
```

Enable the user socket:

```bash
systemctl --user enable --now podman.socket
```

Point Docker-compatible clients (including `act`) at the Podman socket:

```bash
export DOCKER_HOST="unix://$XDG_RUNTIME_DIR/podman/podman.sock"
```

Start the application from the same terminal if your environment requires that
variable to be present.

You can verify the socket is active with:

```bash
systemctl --user status podman.socket
```

A Docker installation can also be used instead, provided its daemon is running
and accessible to your user.

## Run from source

Clone the repository and enter its directory:

```bash
git clone https://github.com/OWNER/REPOSITORY.git
cd REPOSITORY
```

Create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

If the repository contains a `requirements.txt`, install it:

```bash
python -m pip install -r requirements.txt
```

Launch the app:

```bash
python3 app.py
```

The `act` executable must be installed and available on `PATH` when running from
source, unless the application is configured to use a local `act` binary.

## Build the Linux AppImage with GitHub Actions

The repository's workflow is intended to build an x86_64 AppImage automatically.

1. Push the repository, including `.github/workflows/appimage.yml`, to GitHub.
2. Open the repository's **Actions** tab.
3. Run **Build Local Actions Runner AppImage**, or push a change to the
   configured branch.
4. Open the completed workflow run.
5. Download the `LocalActionsRunner-Linux-AppImage` artifact.

The AppImage is a build artifact, not a complete container environment. Docker
or Podman must still be installed and configured on the computer where workflows
will run.

## Using the application

1. Start Docker or the Podman socket.
2. Open Local Actions Runner.
3. Select the local repository containing the workflow.
4. Choose the workflow YAML file.
5. Select the event to simulate (for example, `push` or `workflow_dispatch`).
6. Optionally enter a job ID or change the runner image mapping.
7. Use dry-run mode first if you want to inspect what `act` intends to execute.
8. Start the run and inspect the output.

Workflow execution can run arbitrary commands and download code or dependencies.
Only run workflows and actions you trust. Consider using a disposable repository
or isolated environment when testing unfamiliar workflows.

## Troubleshooting

### The app cannot connect to Docker

Make sure Docker is running, or that the Podman user socket is active. For
rootless Podman, confirm `DOCKER_HOST` points to the socket shown above and that
the app was launched from an environment where that variable is set.

### A workflow behaves differently from GitHub

Local execution through `act` is not identical to GitHub-hosted runners. Check
the workflow's use of secrets, GitHub context, service containers, permissions,
runner images, and GitHub-hosted services.

### An action cannot be downloaded or executed

Check network access and the action's requirements. Some actions depend on
GitHub APIs, hosted services, or runner features that may not be available
locally.

## Project status

This project is under active development. The initial focus is local Linux
workflow testing and reliable AppImage packaging. Compatibility and platform
support will evolve as testing identifies gaps.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
