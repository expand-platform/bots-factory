from dataclasses import dataclass


@dataclass
class JobIds:
    """APScheduler job ids. Add string fields here as jobs appear."""

    interval_scan: str = "interval_scan"
    projects_cleanup: str = "projects_cleanup"


JOB_IDS = JobIds()
