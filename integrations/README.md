# Integrations

The pipeline and scheduler code that runs a CAT project unattended: whole files you copy, one folder per platform. Most run the same few jobs: the plain run after a load, the smoke tests first and the rest only when they passed, the results published where the platform shows test results, and a nightly run.

**A run in a pipeline or a scheduler is an unattended run, which CAT calls an autonomous run (also when you start it by hand), and it needs the Enterprise plan**, unlocked by a license key. [Compare plans](https://docs.justcat.it/compare-plans/) says what each plan includes.

| Folder | What it is |
|---|---|
| [`azure-devops/`](azure-devops/) | Azure DevOps YAML pipelines |
| [`azure-devops-classic-releases/`](azure-devops-classic-releases/) | Azure DevOps classic releases, built in the web interface; the settings as text |
| [`github-actions/`](github-actions/) | GitHub Actions workflows |
| [`gitlab/`](gitlab/) | GitLab CI/CD pipelines |
| [`jenkins/`](jenkins/) | Jenkins pipelines (Jenkinsfiles) |
| [`cron/`](cron/) | Shell scripts and a crontab line, Linux and macOS |
| [`windows-task-scheduler/`](windows-task-scheduler/) | PowerShell scripts for Windows Task Scheduler |
| [`sql-server-agent/`](sql-server-agent/) | T-SQL scripts that create SQL Server Agent jobs |
| [`airflow/`](airflow/) | Apache Airflow DAGs, with CAT CLI and with the Python module |

Every README says at the top what was really run and what was only written from the documentation. The files use CAT CLI, which needs no PowerShell and no runtime of its own; the [guides in the documentation](https://docs.justcat.it/how-to-guides/pipelines-and-schedulers/) walk through the same platforms with screenshots, mostly with the PowerShell module. What a pipeline needs, on one page: [Integrations](https://docs.justcat.it/reference/integrations/).
