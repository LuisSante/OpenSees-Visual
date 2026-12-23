from .base import Check, CheckContext, CheckResult, status_for


class DriftCheck(Check):
    def evaluate(self, ctx: CheckContext) -> CheckResult:
        value = max((abs(d) for d in ctx.drifts), default=0.0)
        return CheckResult("drift", "Deriva máxima de entrepiso", value, ctx.drift_limit, "rad",
                           status_for(value, ctx.drift_limit))
