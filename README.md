# Local Actions Runner

Local Actions Runner is a desktop application for testing GitHub Actions
workflows on your own computer. It uses
[`nektos/act`](https://github.com/nektos/act) to execute workflows in containers
and provides a graphical interface for selecting a repository, workflow, event,
and run options.

The goal is to help developers test workflows locally before pushing changes
to GitHub.

> **Compatibility:** `act` supports a substantial portion of GitHub Actions, but
> it is not a complete implementation of GitHub-hosted runners. Some workflows
> may need adjustments or may not run locally, especially those that depend on
> GitHub-hosted services, permissions, secrets, or runner-specific behavior.

## Download

**Download the latest version from the repository's [Releases](../../releases)
page.**

Choose the download for your operating system:

| Operating system | Download |
| --- | --- |
| Linux (x86_64) | AppImage |
| Windows (x64) | ZIP containing the application executable and `act` |
| macOS (Apple Silicon / ARM64) | DMG |

After downloading, follow the relevant launch instructions below. If no release
is available yet, check back later or use a build artifact from the repository's
GitHub Actions page if one has been published for testing.

### Linux

1. Download the Linux AppImage from **Releases**.
2. Open a terminal in the download folder.
3. Make the file executable:

   ```bash
   chmod +x LocalActionsRunner-x86_64.AppImage
   ```

4. Launch it:

   ```bash
   ./LocalActionsRunner-x86_64.AppImage
   ```

A compatible container engine is required. Docker or Podman can be used. On
Fedora with rootless Podman, for example:

```bash
sudo dnf install podman
systemctl --user enable --now podman.socket
export DOCKER_HOST="unix://$XDG_RUNTIME_DIR/podman/podman.sock"
```

Launch the AppImage from the same terminal so it inherits `DOCKER_HOST`.

### Windows

1. Download the Windows ZIP from **Releases**.
2. Extract the ZIP to a folder.
3. Run `LocalActionsRunner.exe`.

A working Docker-compatible container engine must be installed and running.
The `act.exe` helper should remain alongside the application executable.

### macOS

1. Download the macOS DMG from **Releases**.
2. Open the DMG.
3. Move the application to the Applications folder, if desired.
4. Open Local Actions Runner.

A working Docker-compatible container engine must be installed and running.
The packaged `act` helper must remain available to the application. Depending
on macOS security settings, the first launch may require approval in System
Settings.

## Requirements

- A supported operating system and matching release build.
- Docker or a Docker-compatible Podman service/socket.
- Internet access when workflow actions or container images need to be
  downloaded.
- Any additional tools or services required by the workflow being tested.

The application package includes the desktop application and the `act` helper.
It does **not** include Docker or Podman, container images, or every dependency
required by individual workflows.

## Using the application

1. **Start your container engine.** Make sure Docker is running, or that your
   Podman socket is active and configured.
2. **Launch Local Actions Runner.**
3. **Select a repository.** Choose the local folder containing the Git
   repository whose workflow you want to test.
4. **Choose a workflow.** Select the workflow YAML file from the repository's
   `.github/workflows` directory.
5. **Choose an event.** Select the event you want to simulate, such as `push`
   or `workflow_dispatch`.
6. **Optionally choose a job.** If you only want to run one job, enter or select
   its job ID.
7. **Review runner settings.** Check the runner image mapping and other
   available options.
8. **Use dry-run first.** When available, dry-run mode lets you inspect the
   planned execution before starting it.
9. **Run the workflow.** Start the run and follow the output and logs in the
   application.

The exact options shown may vary between application versions.

## Features

- Select a local Git repository.
- Choose a workflow YAML file.
- Select an event to simulate.
- Optionally target a specific job.
- Configure runner image mappings.
- Run in dry-run mode.
- View execution output and logs in the desktop interface.
- Use the bundled `act` executable in packaged releases.

## Security

GitHub Actions workflows can execute shell commands, download dependencies,
access files, and use credentials supplied to them. Only run workflows and
third-party actions that you trust. Be careful when supplying secrets, and
consider using a disposable repository or isolated environment when testing
unfamiliar workflows.

## Troubleshooting

### The application cannot connect to Docker or Podman

Confirm that Docker is running or that the Podman user socket is active. For
rootless Podman, check that `DOCKER_HOST` points to the correct socket and that
the application was launched with that environment variable available.

### A workflow works on GitHub but not locally

Local execution through `act` is not identical to GitHub-hosted execution.
Review the workflow's use of secrets, GitHub context, permissions, service
containers, runner images, and GitHub-hosted services. Some features may not be
available locally.

### An action cannot be downloaded or executed

Check network connectivity and the action's requirements. Some actions depend
on GitHub APIs, hosted services, or runner capabilities that may not be
available in a local environment.

### I found a bug

Open an issue in the repository and include your operating system, application
version, container engine, relevant workflow configuration, and error output.
Remove secrets, tokens, and other sensitive information before sharing logs.

## Project status

Local Actions Runner is under active development. Platform support and workflow
compatibility may change as development continues. Check the
[Releases](../../releases) page for available versions and release notes.

Contributions, bug reports, and feature requests are welcome.

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE).
