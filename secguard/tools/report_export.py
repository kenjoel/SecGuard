import os

class ReportExporterTool:
    """
    Tools for exporting reports.
    """

    def write_report(self, report_markdown: str, filename: str) -> str:
        """
        Writes the markdown report to a local file.
        """
        try:
            with open(filename, "w") as f:
                f.write(report_markdown)
            return f"Report successfully written to {os.path.abspath(filename)}"
        except Exception as e:
            return f"Error writing report: {str(e)}"
