from .base import Check, CheckContext, CheckResult, status_for


class StressCheck(Check):
    def evaluate(self, ctx: CheckContext) -> CheckResult:
        worst = max(ctx.members, key=lambda m: m.utilization)
        return CheckResult(
            "stress",
            "Utilización máxima de elementos",
            worst.utilization,
            1.0,
            "",
            status_for(worst.utilization, 1.0),
            f"elemento {worst.element_id}",
        )
